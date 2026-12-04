import pytest

from pages.alexa_skills_page import AlexaSkillsPage


@pytest.mark.desktop_only
@pytest.mark.alexa_skills
def test_alexa_skill_shows_a_price(alexa_skills_page: AlexaSkillsPage):
    """Opens Alexa Skills, checks the skill sections, and checks that a skill shows a price."""
    # Step 1: Open Alexa Skills
    alexa_skills_page.open_alexa_skills()
    # Step 2: How to use a skill is on the page
    alexa_skills_page.expect_how_to()
    # Step 3: Core skill rows are listed
    alexa_skills_page.expect_core_sections()
    # Step 4: A skill shows a price
    alexa_skills_page.expect_priced_skill()
