"""Linear measured values with local, reproducible Decimal normalization."""
from dataclasses import dataclass
from decimal import Context, Decimal, DecimalException, Inexact, Rounded, ROUND_HALF_EVEN, localcontext
from types import MappingProxyType
from collections.abc import Iterable, Mapping


@dataclass(frozen=True, slots=True, kw_only=True)
class UnitDefinition:
    symbol: str
    dimension: str
    factor: Decimal


@dataclass(frozen=True, slots=True, kw_only=True)
class Measurement:
    original_value: int | Decimal
    original_unit: str | None
    value: Decimal
    unit: str
    dimension: str
    inferred: bool
    rounded: bool


class UnitError(ValueError):
    def __init__(self, code: str, message: str):
        self.code = code
        super().__init__(message)


class UnitRegistry:
    def __init__(self, units: Iterable[UnitDefinition], canonical: Mapping[str, str]):
        entries = {}
        for unit in units:
            if not unit.symbol or not unit.dimension or unit.symbol in entries:
                raise ValueError('Unit symbols/dimensions must be nonempty; symbols must be unique')
            if not isinstance(unit.factor, Decimal) or not unit.factor.is_finite() or unit.factor <= 0:
                raise ValueError('Unit factors must be positive finite Decimal values')
            entries[unit.symbol] = unit
        if set(canonical) != {u.dimension for u in entries.values()}:
            raise ValueError('Each registered dimension needs one canonical unit')
        for dimension, symbol in canonical.items():
            unit = entries.get(symbol)
            if unit is None or unit.dimension != dimension or unit.factor != 1:
                raise ValueError('Canonical units must match their dimension and have factor 1')
        self.units = MappingProxyType(entries)
        self.canonical = MappingProxyType(dict(canonical))

    def get(self, symbol: str) -> UnitDefinition:
        try:
            return self.units[symbol]
        except KeyError as exc:
            raise UnitError('TYPE_UNKNOWN_UNIT', f'Unknown unit {symbol!r}') from exc

    def normalize(self, value: int | Decimal, symbol: str | None, dimension: str, *, infer: bool = False) -> Measurement:
        if type(value) is not int and not isinstance(value, Decimal):
            raise UnitError('TYPE_NUMBER', 'Measurements require integers or Decimal values, not bool/float')
        number = Decimal(value)
        if not number.is_finite():
            raise UnitError('TYPE_NUMBER', 'Measurements must be finite')
        if dimension not in self.canonical:
            raise UnitError('TYPE_UNKNOWN_DIMENSION', f'Unregistered dimension {dimension!r}')
        if symbol is None and not infer:
            raise UnitError('TYPE_UNIT_REQUIRED', f'An explicit {dimension} unit is required')
        unit = self.get(symbol if symbol is not None else self.canonical[dimension])
        if unit.dimension != dimension:
            raise UnitError('TYPE_UNIT_DIMENSION', f'{unit.symbol} measures {unit.dimension}, not {dimension}')
        try:
            with localcontext(Context(prec=34, rounding=ROUND_HALF_EVEN)) as context:
                context.clear_flags()
                normalized = number * unit.factor
                rounded = context.flags[Inexact] or context.flags[Rounded]
        except DecimalException as exc:
            raise UnitError('TYPE_NUMERIC_RANGE', 'Measurement exceeds the Decimal normalization range') from exc
        return Measurement(original_value=value, original_unit=symbol, value=normalized,
                           unit=self.canonical[dimension], dimension=dimension,
                           inferred=symbol is None, rounded=rounded)
