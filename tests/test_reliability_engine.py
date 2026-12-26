from data_fusion.reliability_engine import calculate_reliability


def test_reliable_data():
    data = {
        "temperature": 25.5,
        "humidity": 60,
        "wind_speed": 10
    }

    result = calculate_reliability(
        source_name="Open-Meteo",
        data=data,
        required_fields=["temperature", "humidity", "wind_speed"]
    )

    assert result["status"] == "RELIABLE"
    assert result["reliability_score"] == 100


def test_empty_data():
    result = calculate_reliability(
        source_name="NASA FIRMS",
        data=[]
    )

    assert result["status"] == "NO_OBSERVATIONS"
    assert result["reliability_score"] is None
    assert result["observation_available"] is False


def test_failed_retrieval():
    result = calculate_reliability(
        source_name="Test Source",
        data=None,
        retrieval_success=False
    )

    assert result["status"] == "FAILED"
    assert result["reliability_score"] == 0
