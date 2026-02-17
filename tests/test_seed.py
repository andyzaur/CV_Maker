from app.models import Project, Experience, CVVariant, Settings
from seed import seed


def test_seed_populates_all_tables(db):
    seed(db)
    assert db.query(Project).count() == 6
    assert db.query(Experience).count() == 4
    assert db.query(CVVariant).count() == 2
    assert db.query(Settings).count() == 2


def test_seed_is_idempotent(db):
    seed(db)
    seed(db)
    assert db.query(Project).count() == 6


def test_seed_cv_variants_have_all_project_ids(db):
    seed(db)
    all_project_ids = [p.id for p in db.query(Project).order_by(Project.sort_order).all()]
    variants = db.query(CVVariant).all()
    for variant in variants:
        assert variant.included_project_ids == all_project_ids
        assert variant.summary is not None
        assert variant.skills_overrides is not None


def test_seed_experience_sections(db):
    seed(db)
    experience_count = db.query(Experience).filter_by(section="experience").count()
    extracurricular_count = db.query(Experience).filter_by(section="extracurricular").count()
    assert experience_count == 2
    assert extracurricular_count == 2


def test_seed_settings_values(db):
    seed(db)
    ghosting = db.query(Settings).filter_by(key="ghosting_threshold_days").first()
    assert ghosting is not None
    assert ghosting.value == "14"
    latex = db.query(Settings).filter_by(key="latex_compiler").first()
    assert latex is not None
    assert latex.value == "tectonic"
