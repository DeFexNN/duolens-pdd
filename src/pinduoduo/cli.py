"""Pinduoduo command line client."""

from __future__ import annotations

import csv
import json
import sys
from collections.abc import Callable
from enum import Enum
from typing import Annotated, Any

import typer
from pydantic import BaseModel, ValidationError
from rich.console import Console
from rich.table import Table
from rich.text import Text

from .client import PinduoduoClient
from .exceptions import PinduoduoError

app = typer.Typer(no_args_is_help=True, pretty_exceptions_show_locals=False)


class Output(str, Enum):
    table = "table"
    json = "json"
    csv = "csv"


Format = Annotated[Output, typer.Option("--format", "-f")]
Limit = Annotated[int, typer.Option(min=1)]


def _show(value: Any, output: Output) -> None:
    def unpack(obj: Any) -> Any:
        return obj.model_dump(mode="json") if isinstance(obj, BaseModel) else obj

    data = [unpack(x) for x in value] if isinstance(value, list) else unpack(value)
    if output == Output.json:
        typer.echo(json.dumps(data, ensure_ascii=False))
        return
    rows = data if isinstance(data, list) else [data]
    columns = list(dict.fromkeys(key for row in rows for key in row))
    if output == Output.table and "title" in columns:
        columns = [
            key
            for key in ("id", "title", "price", "min_price", "similarity_score", "url")
            if key in columns
        ]

    def cell(item: Any) -> str:
        if isinstance(item, (dict, list)):
            return json.dumps(item, ensure_ascii=False)
        return "" if item is None else str(item)

    if output == Output.csv:
        writer = csv.writer(sys.stdout)
        writer.writerow(columns)
        for row in rows:
            writer.writerow([cell(row.get(key)) for key in columns])
    else:
        if not rows:
            typer.echo("No results")
            return
        table = Table(*columns)
        for row in rows:
            table.add_row(*(Text(cell(row.get(key))) for key in columns))
        Console().print(table)


def _execute(operation: Callable[[PinduoduoClient], Any], output: Output) -> None:
    try:
        with PinduoduoClient.from_env() as client:
            _show(operation(client), output)
    except ValidationError:
        typer.echo("Invalid provider data or client settings", err=True)
        raise typer.Exit(1) from None
    except (PinduoduoError, ValueError, OSError) as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(1) from None


@app.command()
def search(query: str, limit: Limit = 30, output: Format = Output.table) -> None:
    _execute(lambda c: c.search_by_text(query, limit=limit), output)


@app.command("image-search")
def image_search(image: str, limit: Limit = 30, output: Format = Output.table) -> None:
    _execute(lambda c: c.search_by_image(image, limit=limit), output)


@app.command()
def product(product_id: str, output: Format = Output.table) -> None:
    _execute(lambda c: c.get_product(product_id), output)


@app.command()
def similar(product_id: str, limit: Limit = 30, output: Format = Output.table) -> None:
    _execute(lambda c: c.search_similar(product_id, limit=limit), output)


@app.command()
def categories(output: Format = Output.table) -> None:
    _execute(lambda c: c.get_categories(), output)


@app.command()
def shop(shop_id: str, output: Format = Output.table) -> None:
    _execute(lambda c: c.get_shop(shop_id), output)


@app.command()
def capabilities(output: Format = Output.table) -> None:
    def rows(c: PinduoduoClient) -> list[dict[str, Any]]:
        info = c.capabilities()
        methods = info.pop("methods")
        return [{"feature": k, "status": v} for k, v in (info | methods).items()]

    _execute(rows, output)


@app.command()
def doctor(output: Format = Output.table) -> None:
    """Inspect local settings and provider configuration without contacting Pinduoduo."""

    def check(c: PinduoduoClient) -> dict[str, Any]:
        info = c.capabilities()
        info["catalog_size"] = len(info.pop("methods"))
        return info

    _execute(check, output)
