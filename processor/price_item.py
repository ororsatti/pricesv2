from enum import IntEnum
from pathlib import Path
from typing import Any, TypedDict
from xml.etree.ElementTree import Element
from dateutil.parser import parse as date_parse
from dataclasses import dataclass, asdict
import xml.etree.ElementTree as ET


class ItemPriceStatus(IntEnum):
    DISCONTINUED = 0
    PRICE = 1
    NEWLY_ADDED = 2


class FieldDetail(TypedDict):
    variants: list[str]
    required: bool


NormalizationTable = dict[str, FieldDetail]

PRICE_ITEM_FIELDS: dict[str, FieldDetail] = {
    "price_update_date": {
        "variants": ["PriceUpdateDate", "PriceUpdateTime"],
        "required": True,
    },
    "item_code": {"variants": ["ItemCode"], "required": True},
    "item_type": {"variants": ["ItemType"], "required": True},
    "item_name": {"variants": ["ItemName", "ItemNm"], "required": True},
    "item_status": {"variants": ["ItemStatus"], "required": True},
    "item_price": {"variants": ["ItemPrice"], "required": True},
    "manufacturer_name": {
        "variants": ["ManufacturerName", "ManufactureName"],
        "required": False,
    },
    "allow_discount": {"variants": ["AllowDiscount"], "required": False},
    "manufacturer_country": {"variants": ["ManufactureCountry"], "required": False},
    "manufacturer_item_description": {
        "variants": [
            "ManufacturerItemDescription",
            "ManufactureItemDescription",
        ],
        "required": False,
    },
    "unit_quantity": {"variants": ["UnitQty"], "required": False},
    "quantity": {"variants": ["Quantity"], "required": False},
    "unit_of_measure": {"variants": ["UnitOfMeasure"], "required": False},
    "is_weighted": {
        "variants": ["bIsWeighted", "blsWeighted", "BisWeighted"],
        "required": False,
    },
    "quantity_in_package": {"variants": ["QtyInPackage"], "required": False},
    "unit_of_measure_price": {"variants": ["UnitOfMeasurePrice"], "required": False},
}

FIELD_DEFAULTS = {
    "manufacturer_name": "לא ידוע",
    "is_weighted": "0",
    "unit_of_measure": "unit",
    "unit_quantity": "unit",
    "quantity": "1",
    "allow_discount": "0",
}

UNITS_TABLE = {
    "kg": ["קילוגרם", "קג", "ק״ג", "kilogram"],
    "g": ["גרם", "גר׳", "gram"],
    "mg": ["מיליגרם", "מג", "מ״ג", "milligram"],
    "l": ["ליטר", "ל׳", "liter"],
    "ml": ["מיליליטר", "מל", "מ״ל", "milliliter"],
    "unit": ["יחידה", "יח", "יח׳", "unit", "pcs"],
    "cup": ["כוס", "כוסות", "cup"],
    "tbsp": ["כף", "כפות", "tbsp", "tablespoon"],
    "tsp": ["כפית", "כפיות", "tsp", "teaspoon"],
    "package": ["אריזה", "חבילה", "חב׳", "package", "pack"],
    "meter": ["מטר", "מ׳", "meter"],
    "cm": ["סנטימטר", "סמ", "ס״מ", "cm", "centimeter"],
}


def parse_unit(raw: dict[str, str]):
    unit_qty_raw = raw.get("unit_quantity", "").strip()
    uom_raw = raw.get("unit_of_measure", "").strip()

    norm_key = "unit"

    for key, aliases in UNITS_TABLE.items():
        if unit_qty_raw in aliases:
            norm_key = key
            break

    if unit_qty_raw and unit_qty_raw in uom_raw:
        normalized_uom = uom_raw.replace(unit_qty_raw, norm_key).strip()
    else:
        normalized_uom = uom_raw if uom_raw else f"1 {norm_key}"

    return norm_key, normalized_uom


def get_raw_item_from_xml(
    xmlItem: Element, normalization_table: NormalizationTable
) -> dict[str, str] | None:
    raw = {}

    for field in PRICE_ITEM_FIELDS:
        is_required = PRICE_ITEM_FIELDS[field]["required"]
        options = PRICE_ITEM_FIELDS[field]["variants"]

        for option in options:
            value = xmlItem.findtext(option)
            if value is None:
                continue

            raw[field] = value
            break

        if raw.get(field) is None:
            if field in FIELD_DEFAULTS and not is_required:
                raw[field] = FIELD_DEFAULTS[field]
            else:
                return None

    return raw


@dataclass
class PriceItem:
    code: str
    name: str
    price: float
    total_quantity: float
    is_weighted: bool
    price_update_date: int
    unit_type: str
    unit_of_measure: str
    unit_of_measure_price: float
    status: ItemPriceStatus
    manufacturer: str | None = None

    @classmethod
    def from_xml(cls, xml_item: Element):
        raw = get_raw_item_from_xml(xml_item, PRICE_ITEM_FIELDS)
        if raw is None:
            return None

        unit_type, unit_of_measure = parse_unit(raw)
        status_raw = raw.get("item_status") or "1"
        quantity_raw = (raw["quantity"] or "1").replace("כ", "")
        raw_unit_of_measure_price = raw["unit_of_measure_price"] or "0"

        return cls(
            code=raw["item_code"],
            name=raw["item_name"],
            price=float(raw["item_price"]),
            total_quantity=float(quantity_raw),
            is_weighted=int(raw["is_weighted"]) == 1,
            price_update_date=int(
                date_parse(raw["price_update_date"], dayfirst=True).timestamp()
            ),
            manufacturer=raw.get("manufacturer_name"),
            unit_type=unit_type,
            unit_of_measure=unit_of_measure,
            unit_of_measure_price=float(raw_unit_of_measure_price),
            status=ItemPriceStatus(int(status_raw)),
        )

    def to_dict(self):
        return asdict(self)

    def __repr__(self):
        weight_status = "(Weighted)" if self.is_weighted else ""
        return (
            f"[{self.code}] {self.name} {weight_status}\n"
            f"Price: {self.price} ILS | Total Qty: {self.total_quantity} {self.unit_type}\n"
            f"Ref Price: {self.unit_of_measure_price} per {self.unit_of_measure}\n"
        )

    @classmethod
    def from_dict(cls, data: dict[str, Any]):
        data["status"] = ItemPriceStatus(data["status"])

        return cls(**data)
