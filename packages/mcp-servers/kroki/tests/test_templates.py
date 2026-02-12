"""Tests for the TemplateLibrary.

Loads templates from the actual templates directory to verify the full
template set works end-to-end with rendering.
"""

from pathlib import Path

import pytest

from kroki_mcp.templates import TemplateLibrary, Template, TemplateInfo

# The templates directory relative to this test file:
#   tests/ -> ../templates/
TEMPLATE_DIR = Path(__file__).parent.parent / "templates"


@pytest.fixture
def lib() -> TemplateLibrary:
    """Template library loaded from the real templates directory."""
    return TemplateLibrary(template_dir=str(TEMPLATE_DIR))


# ===========================================================================
# Loading
# ===========================================================================


class TestTemplateLoading:

    def test_template_dir_exists(self) -> None:
        assert TEMPLATE_DIR.exists(), f"Template directory not found: {TEMPLATE_DIR}"

    def test_loads_templates(self, lib: TemplateLibrary) -> None:
        assert len(lib.templates) > 0

    def test_loads_all_15_templates(self, lib: TemplateLibrary) -> None:
        assert len(lib.templates) == 15, (
            f"Expected 15 templates, got {len(lib.templates)}. "
            f"Found: {sorted(lib.templates.keys())}"
        )

    def test_all_templates_are_template_objects(self, lib: TemplateLibrary) -> None:
        for name, tmpl in lib.templates.items():
            assert isinstance(tmpl, Template), f"Template '{name}' is not a Template"

    def test_nonexistent_dir_returns_empty(self) -> None:
        lib = TemplateLibrary(template_dir="/nonexistent/path")
        assert len(lib.templates) == 0


# ===========================================================================
# list_templates
# ===========================================================================


class TestListTemplates:

    def test_returns_all_15(self, lib: TemplateLibrary) -> None:
        templates = lib.list_templates()
        assert len(templates) == 15

    def test_returns_template_info_objects(self, lib: TemplateLibrary) -> None:
        templates = lib.list_templates()
        for t in templates:
            assert isinstance(t, TemplateInfo)

    def test_template_info_has_required_fields(self, lib: TemplateLibrary) -> None:
        templates = lib.list_templates()
        for t in templates:
            assert t.name
            assert t.description
            assert t.category
            assert t.diagram_type

    def test_filter_by_databases_category(self, lib: TemplateLibrary) -> None:
        templates = lib.list_templates(category="databases")
        assert len(templates) == 3
        for t in templates:
            assert t.category == "databases"

    def test_filter_by_architecture_category(self, lib: TemplateLibrary) -> None:
        templates = lib.list_templates(category="architecture")
        assert len(templates) == 4
        for t in templates:
            assert t.category == "architecture"

    def test_filter_by_workflows_category(self, lib: TemplateLibrary) -> None:
        templates = lib.list_templates(category="workflows")
        assert len(templates) == 3
        for t in templates:
            assert t.category == "workflows"

    def test_filter_by_patterns_category(self, lib: TemplateLibrary) -> None:
        templates = lib.list_templates(category="patterns")
        assert len(templates) == 3
        for t in templates:
            assert t.category == "patterns"

    def test_filter_by_cloud_category(self, lib: TemplateLibrary) -> None:
        templates = lib.list_templates(category="cloud")
        assert len(templates) == 2
        for t in templates:
            assert t.category == "cloud"

    def test_filter_by_nonexistent_category(self, lib: TemplateLibrary) -> None:
        templates = lib.list_templates(category="nonexistent")
        assert len(templates) == 0


# ===========================================================================
# get_template
# ===========================================================================


class TestGetTemplate:

    def test_get_existing_template(self, lib: TemplateLibrary) -> None:
        template = lib.get_template("ecommerce-database")
        assert isinstance(template, Template)
        assert template.name == "ecommerce-database"
        assert template.diagram_type == "erd"
        assert template.category == "databases"

    def test_get_template_has_source(self, lib: TemplateLibrary) -> None:
        template = lib.get_template("ecommerce-database")
        assert template.template  # Non-empty template source
        assert "[Customer]" in template.template

    def test_get_template_has_variables(self, lib: TemplateLibrary) -> None:
        template = lib.get_template("ecommerce-database")
        assert "include_reviews" in template.variables
        assert "include_wishlists" in template.variables

    def test_get_missing_template_raises_key_error(self, lib: TemplateLibrary) -> None:
        with pytest.raises(KeyError, match="not found"):
            lib.get_template("nonexistent-template")

    def test_get_microservices_template(self, lib: TemplateLibrary) -> None:
        template = lib.get_template("microservices-basic")
        assert template.diagram_type == "c4plantuml"
        assert template.category == "architecture"

    def test_get_singleton_pattern_template(self, lib: TemplateLibrary) -> None:
        template = lib.get_template("design-pattern-singleton")
        assert template.diagram_type == "plantuml"
        assert template.category == "patterns"


# ===========================================================================
# render_template
# ===========================================================================


class TestRenderTemplate:

    def test_render_with_defaults(self, lib: TemplateLibrary) -> None:
        rendered, diagram_type = lib.render_template("ecommerce-database")
        assert diagram_type == "erd"
        assert "[Customer]" in rendered
        assert "[Product]" in rendered
        # Default include_reviews=True, so Review should appear
        assert "[Review]" in rendered

    def test_render_with_custom_variables(self, lib: TemplateLibrary) -> None:
        rendered, diagram_type = lib.render_template(
            "ecommerce-database",
            include_reviews=False,
            include_wishlists=True,
        )
        assert diagram_type == "erd"
        assert "[Wishlist]" in rendered
        # Reviews disabled
        assert "[Review]" not in rendered

    def test_render_returns_tuple(self, lib: TemplateLibrary) -> None:
        result = lib.render_template("ecommerce-database")
        assert isinstance(result, tuple)
        assert len(result) == 2
        rendered_source, diagram_type = result
        assert isinstance(rendered_source, str)
        assert isinstance(diagram_type, str)

    def test_render_singleton_default(self, lib: TemplateLibrary) -> None:
        rendered, diagram_type = lib.render_template("design-pattern-singleton")
        assert diagram_type == "plantuml"
        assert "@startuml" in rendered
        assert "@enduml" in rendered
        # Default class_name is "DatabaseConnection"
        assert "DatabaseConnection" in rendered

    def test_render_singleton_custom_name(self, lib: TemplateLibrary) -> None:
        rendered, diagram_type = lib.render_template(
            "design-pattern-singleton",
            class_name="CacheManager",
        )
        assert "CacheManager" in rendered
        assert "DatabaseConnection" not in rendered

    def test_render_missing_template_raises_key_error(
        self, lib: TemplateLibrary
    ) -> None:
        with pytest.raises(KeyError, match="not found"):
            lib.render_template("nonexistent-template")

    def test_render_microservices_with_custom_services(
        self, lib: TemplateLibrary
    ) -> None:
        rendered, diagram_type = lib.render_template(
            "microservices-basic",
            services=["billing", "inventory"],
            database="MySQL",
        )
        assert diagram_type == "c4plantuml"
        assert "Billing" in rendered  # title-cased via Jinja2
        assert "Inventory" in rendered
        assert "MySQL" in rendered


# ===========================================================================
# get_categories
# ===========================================================================


class TestGetCategories:

    def test_returns_list(self, lib: TemplateLibrary) -> None:
        categories = lib.get_categories()
        assert isinstance(categories, list)

    def test_correct_category_count(self, lib: TemplateLibrary) -> None:
        categories = lib.get_categories()
        # All 5 categories have at least one template
        assert len(categories) == 5

    def test_category_dict_shape(self, lib: TemplateLibrary) -> None:
        categories = lib.get_categories()
        for cat in categories:
            assert "name" in cat
            assert "template_count" in cat
            assert isinstance(cat["template_count"], int)
            assert cat["template_count"] > 0

    def test_databases_count(self, lib: TemplateLibrary) -> None:
        categories = lib.get_categories()
        db_cat = next(c for c in categories if c["name"] == "databases")
        assert db_cat["template_count"] == 3

    def test_architecture_count(self, lib: TemplateLibrary) -> None:
        categories = lib.get_categories()
        arch_cat = next(c for c in categories if c["name"] == "architecture")
        assert arch_cat["template_count"] == 4

    def test_cloud_count(self, lib: TemplateLibrary) -> None:
        categories = lib.get_categories()
        cloud_cat = next(c for c in categories if c["name"] == "cloud")
        assert cloud_cat["template_count"] == 2

    def test_all_category_names(self, lib: TemplateLibrary) -> None:
        categories = lib.get_categories()
        names = {c["name"] for c in categories}
        assert names == {"databases", "architecture", "workflows", "patterns", "cloud"}
