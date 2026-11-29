from collections import Counter
from datetime import date
from decimal import Decimal

import pytest

from emporio_assistant.application.ports import DataUnavailable
from emporio_assistant.domain.models import OrderStatus, ProductStatus, PurchaseChannel
from emporio_assistant.infrastructure.csv_source import read_csv
from emporio_assistant.infrastructure.curation import (
    build_records,
    build_silver,
    find_issues,
    load_dataset,
    read_bronze,
    read_corrections,
)

ORIGINAL = "desafio_tecnico_ai_eng - {}.csv"


@pytest.fixture(scope="module")
def dataset(data_dir):
    return load_dataset(data_dir)


@pytest.fixture(scope="module")
def orders(dataset):
    return {
        order.order_id: order
        for customer_id in range(1, 51)
        for order in dataset.orders.orders_for_customer(customer_id)
    }


def test_there_are_19_corrections(data_dir):
    corrections = read_corrections(data_dir / "curated")

    assert Counter(c.table for c in corrections) == {"orders": 10, "products": 8, "policy": 1}


@pytest.mark.parametrize(
    ("order_id", "total"),
    [
        (1, "10924.05"),
        (5, "4369.05"),
        (10, "8295.40"),
        (13, "1804.05"),
        (17, "654.55"),
        (3, "3498"),
        (20, "1488"),
    ],
)
def test_corrected_order_totals(orders, order_id, total):
    assert orders[order_id].total_brl == Decimal(total)


@pytest.mark.parametrize("order_id", [9, 16, 18])
def test_corrected_payment_methods(orders, order_id):
    assert orders[order_id].payment_method == "credit_3x"


@pytest.mark.parametrize(
    ("product_id", "description"),
    [
        (
            135,
            "Contrabaixo elétrico Music Man de 4 cordas, com corpo em Ash e braço em Maple, "
            "na cor vermelha. Indicado para funk e rock.",
        ),
        (
            136,
            "Contrabaixo elétrico Ibanez de 4 cordas, com corpo em Ash e braço em Maple, "
            "na cor vermelha. Peso e punch nos graves.",
        ),
        (
            137,
            "Contrabaixo elétrico Yamaha de 4 cordas, com corpo em Ash e braço em Maple, "
            "na cor preta. Indicado para linhas de baixo modernas.",
        ),
        (
            139,
            "Bateria acústica Yamaha de 5 peças, com cascos em Maple e ferragens inclusas, na cor azul.",
        ),
        (
            140,
            "Bateria acústica Pearl de 5 peças, com cascos em Maple e ferragens inclusas, na cor preta.",
        ),
        (142, "Sintetizador Korg com 61 teclas e polifonia de 128 vozes, na cor preta."),
        (
            144,
            "Sintetizador Roland com 61 teclas e polifonia de 128 vozes, na cor preta. "
            "Indicado para estudos e apresentações.",
        ),
    ],
)
def test_corrected_descriptions(dataset, product_id, description):
    assert dataset.catalog.products()[product_id].description == description


def test_product_130_is_on_sale(dataset):
    assert dataset.catalog.products()[130].status is ProductStatus.ACTIVE


def test_counts_after_treatment(dataset, orders):
    products = dataset.catalog.products().values()

    assert len(dataset.catalog.categories()) == 9
    assert Counter(p.status for p in products) == {
        ProductStatus.ACTIVE: 75,
        ProductStatus.DISCONTINUED: 2,
        ProductStatus.COMING_SOON: 1,
    }
    assert len(orders) == 22
    assert sum(len(order.items) for order in orders.values()) == 24
    assert len(dataset.catalog.promotions()) == 25
    assert sum(p.is_active for p in dataset.catalog.promotions()) == 4


@pytest.mark.parametrize(
    ("product_id", "name", "category_id", "price", "stock", "status"),
    [
        (201, "Flauta Transversal Yamaha Sopro 1 Student", 6, "3290.00", 4, "active"),
        (202, "Clarinete Eagle Sopro 2 Student Sib", 6, "1490.00", 6, "active"),
        (203, "Saxofone Alto Yamaha Sopro 3 Studio Mib", 6, "7990.00", 3, "active"),
        (204, "Saxofone Tenor Eagle Sopro 4 Studio Sib", 6, "5490.00", 0, "active"),
        (205, "Trompete Michael Metal 1 Student Sib", 7, "1590.00", 7, "active"),
        (206, "Trompete Yamaha Metal 2 Studio Sib", 7, "5290.00", 5, "active"),
        (207, "Trombone de Vara Eagle Metal 3 Studio", 7, "3790.00", 2, "active"),
        (208, "Tuba Weril Metal 4 Pro Sib", 7, "12900.00", 1, "active"),
        (209, "Violino Michael Cordas 1 Student 4/4", 8, "649.00", 8, "active"),
        (210, "Violino Eagle Cordas 2 Studio 4/4", 8, "899.00", 10, "active"),
        (211, "Viola de Arco Eagle Cordas 3 Studio", 8, "1250.00", 3, "active"),
        (212, "Violoncelo Eagle Cordas 4 Studio 4/4", 8, "3490.00", 2, "active"),
        (213, "Contrabaixo Acústico Eagle Cordas 5 Pro 3/4", 8, "8490.00", 0, "coming_soon"),
    ],
)
def test_synthetic_products(dataset, product_id, name, category_id, price, stock, status):
    product = dataset.catalog.products()[product_id]

    assert (product.name, product.category_id, product.stock_quantity) == (name, category_id, stock)
    assert (product.price_brl, product.status) == (Decimal(price), ProductStatus(status))
    assert product.description and product.specs
    assert not any(p.product_id == product_id for p in dataset.catalog.promotions())


def test_synthetic_products_are_older_than_the_orders(data_dir, orders):
    rows = read_csv(data_dir / "curated" / "products_added.csv", ["created_at"])
    first_order = min(order.order_date for order in orders.values())

    assert len(rows) == 13
    assert all(row.calendar_date("created_at") < first_order for row in rows)


def test_purchase_channel_and_delivery_date(orders):
    assert all(orders[i].purchase_channel is PurchaseChannel.ONLINE for i in range(1, 22))
    assert all(orders[i].delivered_at == orders[i].estimated_delivery for i in range(1, 8))
    assert all(orders[i].delivered_at is None for i in range(8, 21))


def test_synthetic_orders(orders):
    online, store = orders[21], orders[22]

    assert (online.customer_id, online.order_date, online.delivered_at) == (
        2,
        date(2026, 3, 16),
        date(2026, 3, 20),
    )
    assert (online.total_brl, online.payment_method) == (Decimal("699.90"), "credit_3x")
    assert (online.tracking_code, online.estimated_delivery) == ("BRZZ2100021BR", date(2026, 3, 20))
    assert [(item.product_id, item.quantity) for item in online.items] == [(87, 1)]
    assert (store.customer_id, store.order_date, store.delivered_at) == (
        3,
        date(2026, 3, 21),
        date(2026, 3, 21),
    )
    assert (store.total_brl, store.payment_method) == (Decimal("429.90"), "debit")
    assert (store.tracking_code, store.estimated_delivery) == (None, None)
    assert [(item.product_id, item.quantity) for item in store.items] == [(83, 1)]
    assert store.purchase_channel is PurchaseChannel.STORE
    assert online.status is store.status is OrderStatus.DELIVERED


def test_findings_detected_on_bronze(dataset):
    found = {finding.code: finding.record_ids for finding in dataset.report.findings}

    assert found == {
        "Q01": (6, 7, 8),
        "Q02": (96,),
        "Q03": (113, 136),
        "Q04": (130,),
        "Q05": (135, 136, 137, 139, 140, 142, 144),
        "Q06": (3, 20),
        "Q07": (3, 14),
        "Q08": (1, 5, 10, 13, 17),
        "Q09": (9, 16, 18),
        "Q10": tuple(range(1, 26)),
        "Q11": tuple(range(1, 21)),
        "Q12": tuple(range(1, 21)),
    }


def test_silver_resolves_findings_or_keeps_them_on_purpose(data_dir):
    silver = build_silver(read_bronze(data_dir), data_dir / "curated")
    found = {finding.code: finding.record_ids for finding in find_issues(silver)}

    assert found == {
        "Q02": (96, 204),  # 204 é sintético e entra sem estoque de propósito
        "Q03": (113, 136),
        "Q10": tuple(range(1, 26)),
        "Q12": tuple(range(1, 23)),
    }


def test_bronze_keeps_the_original_values(data_dir):
    bronze = build_records(read_bronze(data_dir))

    assert (len(bronze.products), len(bronze.orders)) == (65, 20)
    assert bronze.orders[1].total_brl == Decimal("11499")
    assert bronze.products[130].status is ProductStatus.COMING_SOON


def test_report_is_clean_and_written_in_portuguese(dataset):
    lines = dataset.report.lines()

    assert dataset.report.errors == dataset.report.warnings == ()
    assert "Erros bloqueantes: 0" in lines
    assert any("78 produtos (75 ativos, 2 descontinuados, 1 em breve)" in line for line in lines)
    assert any(line.startswith("Q06, pedidos com total diferente") for line in lines)


def test_customer_personal_data_is_not_read(data_dir):
    rows = read_bronze(data_dir)["customers"]

    assert len(rows) == 50
    assert all(set(row.values) == {"customer_id", "name"} for row in rows)


def test_order_repository(dataset):
    assert dataset.orders.customer(999) is None
    assert dataset.orders.customer(3).customer_id == 3
    assert [order.order_id for order in dataset.orders.orders_for_customer(3)] == [1, 19, 22]
    assert list(dataset.orders.orders_for_customer(999)) == []


def test_catalog_products_are_read_only(dataset):
    with pytest.raises(TypeError):
        dataset.catalog.products()[1] = None


@pytest.mark.parametrize(
    "name",
    [
        ORIGINAL.format("products"),
        ORIGINAL.format("customers"),
        "curated/corrections.csv",
        "curated/order_delivery.csv",
    ],
)
def test_missing_file_blocks_loading(data_copy, name):
    (data_copy / name).unlink()

    with pytest.raises(DataUnavailable, match="Não foi possível ler"):
        load_dataset(data_copy)


@pytest.mark.parametrize(
    ("table", "old", "new", "message"),
    [
        ("products", "price_brl", "price", "coluna ausente: price_brl"),
        ("orders", "799.9", "abc", "número decimal inválido"),
        ("orders", "799.9", "NaN", "número decimal inválido"),
        ("orders", "2025-12-10", "10/12/2025", "data inválida"),
        ("orders", "shipped", "lost", "opção desconhecida"),
        ("orders", "boleto", "credit_0x", "forma de pagamento desconhecida"),
        ("products", '""top"":""Linden""', '""top"":1', "JSON"),
        ("order_items", "1,1,93", "1,0,93", "menor que 1"),
        ("order_items", "1,1,93", "1,1,999", "referência"),
        ("order_items", "1,1,93", "999,1,93", "referência"),
        ("order_items", "1,1,93", "1,1,93\r\n1,1,93", "item duplicado"),
        ("order_items", "1,1,93", "1,1", "número de colunas errado"),
        ("categories", "9,Ukuleles", "8,Ukuleles", "ID duplicado"),
        ("promotions", "1,102,10", "1,999,10", "referência"),
    ],
)
def test_broken_original_blocks_loading(data_copy, edit, table, old, new, message):
    edit(ORIGINAL.format(table), old, new)

    with pytest.raises(DataUnavailable, match=message):
        load_dataset(data_copy)


@pytest.mark.parametrize(
    ("name", "old", "new", "message"),
    [
        ("corrections.csv", "total_brl,11499", "total_brl,11498", "valor original não confere"),
        ("corrections.csv", "orders,1,", "orders,999,", "registro não encontrado"),
        ("corrections.csv", "orders,1,", "customers,1,", "tabela ou campo desconhecido"),
        ("corrections.csv", "orders,1,total_brl", "orders,1,notes", "tabela ou campo desconhecido"),
        ("corrections.csv", "orders,5,total_brl,4599", "orders,1,total_brl,11499", "correção repetida"),
        ("products_added.csv", "201,", "81,", "ID duplicado"),
        ("orders_added.csv", "21,2,", "21,999,", "referência"),
        ("order_items_added.csv", "22,1,83", "23,1,83", "referência"),
        ("order_delivery.csv", "22,store,2026-03-21", "", "sem linha em order_delivery"),
        ("order_delivery.csv", "22,store", "99,store", "referência"),
        ("order_delivery.csv", "22,store", "21,store", "ID duplicado"),
        ("order_delivery.csv", "22,store", "22,phone", "opção desconhecida"),
    ],
)
def test_broken_curated_file_blocks_loading(data_copy, edit, name, old, new, message):
    edit(f"curated/{name}", old, new)

    with pytest.raises(DataUnavailable, match=message):
        load_dataset(data_copy)


def test_correction_blocks_when_the_original_value_changed(data_copy, edit):
    edit(ORIGINAL.format("orders"), "11499", "11500")

    with pytest.raises(DataUnavailable, match="valor original não confere"):
        load_dataset(data_copy)


def test_wrong_encoding_blocks_loading(data_copy):
    path = data_copy / ORIGINAL.format("categories")
    path.write_bytes(path.read_bytes().decode("utf-8").encode("latin-1"))

    with pytest.raises(DataUnavailable, match="Não foi possível ler"):
        load_dataset(data_copy)


@pytest.mark.parametrize(
    ("old", "new", "warning"),
    [
        ("699.90", "700.00", "Pedido 21: total diferente do esperado pelos itens."),
        ("credit_3x", "credit_12x", "Pedido 21: parcela abaixo do mínimo."),
    ],
)
def test_inconsistent_order_becomes_a_warning(data_copy, edit, old, new, warning):
    edit("curated/orders_added.csv", old, new)

    report = load_dataset(data_copy).report

    assert report.warnings == (warning,)
    assert f"Aviso: {warning}" in report.lines()


def test_description_citing_another_brand_is_flagged_and_kept(data_copy, edit):
    edit("curated/products_added.csv", "Flauta transversal Yamaha", "Flauta transversal Fender")

    dataset = load_dataset(data_copy)
    product = dataset.catalog.products()[201]

    assert product.data_warnings == ("name_description_mismatch",)
    assert "Fender" in product.description
    assert dataset.report.warnings == ("Produto 201: a descrição cita uma marca diferente da do nome.",)
