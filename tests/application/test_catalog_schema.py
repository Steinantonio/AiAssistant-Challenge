from tests.application.builders import CONTRACT, SCHEMAS


def test_category_enum_comes_from_data():
    contract = CONTRACT[0].input_schema["properties"]["category"]
    published = SCHEMAS[0].input_schema["properties"]["category"]
    assert "enum" not in contract  # o arquivo de contrato não cita categorias
    assert published["enum"] == ["Violões", "Cordas Orquestrais"]
    assert "Violinos e contrabaixos acústicos" in published["description"]
    assert [s.name for s in SCHEMAS] == [s.name for s in CONTRACT]
