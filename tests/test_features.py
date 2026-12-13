from src.feature_engineering import encoder, engineer


def test_prior(tiny):
    assert engineer(tiny).previously_contacted.tolist() == [0, 1]


def test_days(tiny):
    assert engineer(tiny).days_since_previous_contact.tolist() == [0, 50]


def test_loans(tiny):
    assert engineer(tiny).total_loan_types.tolist() == [2, 0]


def test_age(tiny):
    assert engineer(tiny).age_group.tolist() == ["<30", "60+"]


def test_success(tiny):
    assert engineer(tiny).previous_campaign_success.tolist() == [0, 1]


def test_month(bank):
    assert bank.month_number.between(1, 12).all()


def test_unseen(tiny):
    f = engineer(tiny)
    e = encoder().fit(f)
    assert e.transform(f.assign(job="new")).shape == e.transform(f).shape
