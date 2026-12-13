"""Safe metadata filter DSL compiling to predicates."""

from __future__ import annotations

import ast
import operator
import re
from dataclasses import dataclass


class DslError(ValueError):
    pass


@dataclass(frozen=True, slots=True)
class FilterTerm:
    field: str
    operator: str
    value: object

    def matches(self, metadata):
        actual = metadata.get(self.field)
        if actual is None:
            return False
        ops = {
            "==": operator.eq,
            "!=": operator.ne,
            ">=": operator.ge,
            "<=": operator.le,
            ">": operator.gt,
            "<": operator.lt,
        }
        if self.operator == "in":
            return actual in self.value
        if self.operator == "contains":
            return str(self.value).lower() in str(actual).lower()
        try:
            return bool(ops[self.operator](actual, self.value))
        except TypeError:
            return False

    def to_sql(self):
        if self.operator == "in":
            return (
                f"json_extract(metadata, '$.{self.field}') IN ({','.join('?' * len(self.value))})",
                list(self.value),
            )
        sql_op = "=" if self.operator == "==" else "!=" if self.operator == "!=" else self.operator
        return (f"json_extract(metadata, '$.{self.field}') {sql_op} ?", [self.value])


_TERM = re.compile(r"^\s*([A-Za-z_][\w.]*)\s*(>=|<=|!=|==|>|<|:)\s*(.+?)\s*$")


def _coerce(raw):
    text = raw.strip().strip('"').strip("'")
    try:
        return ast.literal_eval(text)
    except Exception:
        return text


def parse_filter(expression):
    terms = []
    for part in str(expression).split():
        match = _TERM.match(part)
        if not match:
            raise DslError(f"cannot parse filter term: {part}")
        field, op, raw = match.groups()
        if op == ":":
            if "," in raw:
                terms.append(FilterTerm(field, "in", tuple(_coerce(x) for x in raw.split(","))))
            elif raw.startswith("~"):
                terms.append(FilterTerm(field, "contains", raw[1:]))
            else:
                terms.append(FilterTerm(field, "==", _coerce(raw)))
        else:
            terms.append(FilterTerm(field, op, _coerce(raw)))
    return terms


class MetadataFilter:
    def __init__(self, terms):
        self.terms = tuple(terms)

    @classmethod
    def parse(cls, expression):
        return cls(parse_filter(expression))

    def matches(self, metadata):
        return all(term.matches(metadata or {}) for term in self.terms)

    def apply(self, items, field="metadata"):
        return [item for item in items if self.matches(item.get(field) or {})]

    def to_sql(self):
        clauses = []
        params = []
        for term in self.terms:
            if term.operator == "contains":
                raise DslError("contains filters cannot be compiled to SQL")
            clause, values = term.to_sql()
            clauses.append(clause)
            params.extend(values)
        return (" AND ".join(clauses), params)
