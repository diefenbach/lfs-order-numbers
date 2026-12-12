"""Tests for the order number generator: formatting and unique numbers under concurrent checkouts."""

import threading

import pytest
from django.db import connection

from lfs_order_numbers.models import OrderNumberGenerator


@pytest.mark.django_db
def test_get_next_counts_up_in_the_stored_format() -> None:
    generator = OrderNumberGenerator.objects.create(id="order_number", format="PRE-%03d-SUF")

    assert [generator.get_next() for _ in range(3)] == ["PRE-001-SUF", "PRE-002-SUF", "PRE-003-SUF"]
    assert OrderNumberGenerator.objects.get(id="order_number").last == 3


@pytest.mark.django_db
def test_get_next_returns_the_plain_number_when_not_formatted() -> None:
    generator = OrderNumberGenerator.objects.create(id="order_number", format="PRE-%03d-SUF")

    assert [generator.get_next(formatted=False) for _ in range(2)] == [1, 2]


@pytest.mark.skipif(connection.vendor != "postgresql", reason="needs row locks; run with PGHOST set (see settings)")
@pytest.mark.django_db(transaction=True)
def test_concurrent_checkouts_get_distinct_numbers() -> None:
    """Each checkout loads the generator, then asks for a number, as lfs.order.utils.add_order does.

    The barrier lets all checkouts load the generator before any of them asks for a number, the moment two
    customers place their orders at once.
    """
    OrderNumberGenerator.objects.create(id="order_number", format="LFS-%05d")
    checkouts = 4
    barrier = threading.Barrier(checkouts)
    numbers: list[str] = []
    errors: list[BaseException] = []

    def checkout() -> None:
        try:
            generator = OrderNumberGenerator.objects.get(id="order_number")
            barrier.wait()
            numbers.append(generator.get_next())
        except BaseException as error:  # noqa: BLE001 - reported by the assertion below
            errors.append(error)
        finally:
            connection.close()

    threads = [threading.Thread(target=checkout) for _ in range(checkouts)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=30)

    assert errors == []
    assert sorted(numbers) == ["LFS-00001", "LFS-00002", "LFS-00003", "LFS-00004"]
    assert OrderNumberGenerator.objects.get(id="order_number").last == checkouts
