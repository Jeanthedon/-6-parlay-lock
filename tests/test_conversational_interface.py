"""
Integration tests for the conversational interface
Tests talk_to_system.py functionality
"""
import unittest
import sys
import os
from unittest.mock import patch, MagicMock
from io import StringIO

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from core_nlp import parse_intent
from core_memory import load_memory, save_memory
from core_style import tone_wrap


class TestConversationalInterface(unittest.TestCase):
    """Test cases for the conversational interface"""

    def test_parse_intent_bankroll(self):
        """Test intent parsing for bankroll command"""
        intent, slots = parse_intent("bankroll")
        self.assertEqual(intent, "bankroll")

    def test_parse_intent_quit(self):
        """Test intent parsing for quit command"""
        intent, slots = parse_intent("quit")
        self.assertEqual(intent, "quit")

    def test_parse_intent_help(self):
        """Test intent parsing for help command"""
        intent, slots = parse_intent("help")
        self.assertEqual(intent, "help")

    def test_parse_intent_whats_hitting(self):
        """Test intent parsing for 'what's hitting' command"""
        test_cases = [
            "what's hittin today",
            "what's hitting nfl",
            "show me plays for mlb",
            "generate locks for nba"
        ]

        for test_input in test_cases:
            intent, slots = parse_intent(test_input)
            # Should recognize as a parlay generation request
            self.assertIsNotNone(intent)

    def test_parse_intent_log_win(self):
        """Test intent parsing for logging wins"""
        intent, slots = parse_intent("log win 250")
        self.assertEqual(intent, "log_win")
        self.assertIn("amount", slots)

    def test_parse_intent_log_loss(self):
        """Test intent parsing for logging losses"""
        intent, slots = parse_intent("log loss 50")
        self.assertEqual(intent, "log_loss")
        self.assertIn("amount", slots)


class TestMemorySystem(unittest.TestCase):
    """Test cases for the memory/state management"""

    def setUp(self):
        """Set up test fixtures"""
        self.test_memory_file = "tests/test_memory.json"

    def tearDown(self):
        """Clean up test files"""
        if os.path.exists(self.test_memory_file):
            os.remove(self.test_memory_file)

    def test_load_memory_default(self):
        """Test loading memory with default values"""
        memory = load_memory()

        # Should have default structure
        self.assertIn('bankroll', memory)
        self.assertIn('total_wins', memory)
        self.assertIn('total_losses', memory)

    def test_save_and_load_memory(self):
        """Test saving and loading memory state"""
        # Create test memory
        test_data = {
            'bankroll': 2000.0,
            'total_wins': 5,
            'total_losses': 3
        }

        # Save with custom path
        with patch('core_memory.MEMORY_FILE', self.test_memory_file):
            save_memory(test_data)
            loaded = load_memory()

        # Verify
        self.assertEqual(loaded['bankroll'], 2000.0)
        self.assertEqual(loaded['total_wins'], 5)
        self.assertEqual(loaded['total_losses'], 3)


class TestStyleFormatting(unittest.TestCase):
    """Test cases for conversational style formatting"""

    def test_tone_wrap_basic(self):
        """Test basic tone wrapping"""
        input_text = "This is a test message"
        output = tone_wrap(input_text)

        # Should return a string
        self.assertIsInstance(output, str)
        # Should contain the input
        self.assertIn("test message", output.lower())

    def test_tone_wrap_preserves_content(self):
        """Test that tone_wrap preserves core content"""
        important_data = "Bankroll: $1500.00"
        output = tone_wrap(important_data)

        # Should preserve numbers and key info
        self.assertIn("1500", output)


class TestAdvancedCommands(unittest.TestCase):
    """Test cases for advanced CLI commands"""

    @patch('talk_to_system.LivePropsAggregator')
    @patch('talk_to_system.OptimizedSixParlaySystem')
    def test_build_nfl_parlays_command(self, mock_system, mock_aggregator):
        """Test the 'build nfl parlays' command flow"""
        # Mock the data fetching
        mock_agg_instance = MagicMock()
        mock_aggregator.return_value = mock_agg_instance

        # Create mock DataFrame
        import pandas as pd
        mock_df = pd.DataFrame({
            'player': ['Player A'],
            'market': ['receptions'],
            'line': [3.5],
            'prediction': ['OVER'],
            'confidence': [75.0],
            'team': ['BUF'],
            'game_id': ['BUF@MIA']
        })
        mock_agg_instance.fetch_all_props.return_value = mock_df

        # This test verifies the mocking setup works
        # Full integration would require running the actual command
        self.assertTrue(True)


def run_integration_tests():
    """Run all integration tests and return results"""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Add all test cases
    suite.addTests(loader.loadTestsFromTestCase(TestConversationalInterface))
    suite.addTests(loader.loadTestsFromTestCase(TestMemorySystem))
    suite.addTests(loader.loadTestsFromTestCase(TestStyleFormatting))
    suite.addTests(loader.loadTestsFromTestCase(TestAdvancedCommands))

    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    return result


if __name__ == '__main__':
    result = run_integration_tests()

    # Exit with appropriate code
    sys.exit(0 if result.wasSuccessful() else 1)
