from django.test import TestCase
from domain.models import TypeInteraction
from domain.type_chart import PokemonType, get_effectiveness
from tutor.items import _generate_multiple_choice, _generate_reverse

class ItemGenerationTest(TestCase):
    def test_bug_super_effective_distractors(self):
        """
        Test that distractors for Bug's super-effective targets do not include
        other super-effective targets (Psychic, Dark).
        """
        interaction = TypeInteraction.objects.create(
            attacker="Bug",
            defender="Grass",
            multiplier=2.0,
            category="super_effective"
        )
        
        # Run multiple times to increase chance of catching random distractor selection issues
        for _ in range(20):
            item = _generate_multiple_choice(interaction)
            
            # Check distractors
            for choice in item.choices:
                if choice == "Grass":
                    continue
                
                # Each distractor should NOT be super effective
                eff = get_effectiveness(PokemonType("Bug"), PokemonType(choice))
                self.assertNotEqual(eff, 2.0, f"{choice} is super effective but listed as distractor for Bug")

    def test_psychic_reverse_distractors(self):
        """
        Test that distractors for 'what is super effective against Psychic' do not include
        other super-effective attackers (Ghost, Dark).
        """
        interaction = TypeInteraction.objects.create(
            attacker="Bug",
            defender="Psychic",
            multiplier=2.0,
            category="super_effective"
        )

        for _ in range(20):
            item = _generate_reverse(interaction)
            
            for choice in item.choices:
                if choice == "Bug":
                    continue
                
                # Each distractor attacker should NOT be super effective against Psychic
                eff = get_effectiveness(PokemonType(choice), PokemonType("Psychic"))
                self.assertNotEqual(eff, 2.0, f"{choice} is super effective against Psychic but listed as distractor")
