"""
Tests for the dialogue system
"""

import pytest
from game.dialogue.parsers import parse_dialogue_script, DialogueLexer, DialogueParser
from game.dialogue.core.models import TokenType, ParsedNode, DialogueLine, ChoiceOption
from game.dialogue.text_effects import TextTransformer, TextPause
from game.dialogue.dialogue_system import DialogueSystem


class TestLexer:
    """Tests for the dialogue lexer"""
    
    def test_dialogue_tokenization(self):
        """Test basic dialogue tokenization"""
        script = "Alice: Hello world!"
        lexer = DialogueLexer(script)
        tokens = lexer.tokenize()
        
        assert tokens[0].type == TokenType.DIALOGUE
        assert tokens[0].value['character'] == 'Alice'
        assert tokens[0].value['text'] == 'Hello world!'
    
    def test_dialogue_with_emotion(self):
        """Test dialogue with emotion"""
        script = "Alice (happy): Hello!"
        lexer = DialogueLexer(script)
        tokens = lexer.tokenize()
        
        assert tokens[0].type == TokenType.DIALOGUE
        assert tokens[0].value['character'] == 'Alice'
        assert tokens[0].value['emotion'] == 'happy'
        assert tokens[0].value['text'] == 'Hello!'
    
    def test_scene_change(self):
        """Test scene change command"""
        script = "[scene classroom]"
        lexer = DialogueLexer(script)
        tokens = lexer.tokenize()
        
        assert tokens[0].type == TokenType.SCENE_CHANGE
        assert tokens[0].value[0] == 'classroom'
    
    def test_character_enter(self):
        """Test character enter command"""
        script = "[enter alice left]"
        lexer = DialogueLexer(script)
        tokens = lexer.tokenize()
        
        assert tokens[0].type == TokenType.CHARACTER_ENTER
        assert tokens[0].value[0] == 'alice'
        assert tokens[0].value[1] == 'left'
    
    def test_inline_pause_in_dialogue(self):
        """Test that [pause] inside dialogue is kept as text"""
        script = "Alice: I need [pause 0.5] to wait"
        lexer = DialogueLexer(script)
        tokens = lexer.tokenize()
        
        # Should be a single DIALOGUE token with the full text including [pause]
        assert tokens[0].type == TokenType.DIALOGUE
        assert '[pause 0.5]' in tokens[0].value['text']
    
    def test_choice_block(self):
        """Test choice block tokenization"""
        script = """[choice]
- Option 1
- Option 2
[endchoice]
"""
        lexer = DialogueLexer(script)
        tokens = lexer.tokenize()
        
        # Filter out NEWLINE tokens for easier testing
        non_newline_tokens = [t for t in tokens if t.type != TokenType.NEWLINE]
        
        assert non_newline_tokens[0].type == TokenType.CHOICE_START
        assert non_newline_tokens[1].type == TokenType.CHOICE_OPTION
        assert non_newline_tokens[1].value == 'Option 1'
        assert non_newline_tokens[2].type == TokenType.CHOICE_OPTION
        assert non_newline_tokens[2].value == 'Option 2'
        assert non_newline_tokens[3].type == TokenType.CHOICE_END


class TestParser:
    """Tests for the dialogue parser"""
    
    def test_parse_simple_dialogue(self):
        """Test parsing simple dialogue"""
        script = "Alice: Hello world!"
        nodes = parse_dialogue_script(script)
        
        assert len(nodes) == 1
        assert nodes[0].type == 'dialogue'
        assert nodes[0].data.character == 'Alice'
        assert nodes[0].data.text == 'Hello world!'
    
    def test_parse_scene_change(self):
        """Test parsing scene change"""
        script = "[scene classroom]"
        nodes = parse_dialogue_script(script)
        
        assert len(nodes) == 1
        assert nodes[0].type == 'scene_change'
        assert nodes[0].data['scene_name'] == 'classroom'
    
    def test_parse_label_and_jump(self):
        """Test parsing labels and jumps"""
        script = """
[label start]
Alice: Hello!
[jump start]
"""
        nodes = parse_dialogue_script(script)
        
        assert len(nodes) == 3
        assert nodes[0].type == 'label'
        assert nodes[0].data['name'] == 'start'
        assert nodes[1].type == 'dialogue'
        assert nodes[2].type == 'jump'
        assert nodes[2].data['target'] == 'start'
        assert nodes[2].data['target_index'] == 0  # Should point to label
    
    def test_parse_choice_with_jump(self):
        """Test parsing choice with jump action"""
        script = """
[choice]
- Go to scene 2
  [jump scene2]
[endchoice]
[label scene2]
Alice: In scene 2
"""
        nodes = parse_dialogue_script(script)
        
        # Find choice node
        choice_node = None
        for node in nodes:
            if node.type == 'choice':
                choice_node = node
                break
        
        assert choice_node is not None
        assert len(choice_node.data) == 1
        assert choice_node.data[0].text == 'Go to scene 2'
        assert len(choice_node.data[0].actions) == 1
        assert choice_node.data[0].actions[0].type == 'jump'
    
    def test_parse_multiple_labels(self):
        """Test parsing multiple labels"""
        script = """
[label first]
Alice: First
[label second]
Bob: Second
[jump first]
"""
        nodes = parse_dialogue_script(script)
        
        # Find jump node
        jump_node = None
        for node in nodes:
            if node.type == 'jump':
                jump_node = node
                break
        
        assert jump_node is not None
        assert jump_node.data['target_index'] == 0  # Should jump to 'first' label


class TestTextTransformer:
    """Tests for text effects and typewriter"""
    
    def test_parse_text_with_pause(self):
        """Test parsing text with inline pause"""
        text = "I need [pause 0.5] to wait"
        transformer = TextTransformer(text)
        
        assert len(transformer.pauses) == 1
        assert transformer.pauses[0].duration == 0.5
        assert transformer.pauses[0].char_position == 7  # After "I need"
    
    def test_parse_text_without_pause(self):
        """Test parsing text without pause"""
        text = "Hello world"
        transformer = TextTransformer(text)
        
        assert len(transformer.pauses) == 0
    
    def test_get_visible_text_removes_tags(self):
        """Test that visible text doesn't include tags"""
        text = "Hello [pause 1.0] world"
        transformer = TextTransformer(text)
        transformer.skip_typewriter()
        
        visible = transformer.get_visible_text()
        assert '[pause 1.0]' not in visible
        assert visible == "Hello  world"


class TestDialogueSystem:
    """Tests for the dialogue system"""
    
    def test_load_script(self):
        """Test loading a script"""
        system = DialogueSystem()
        script = """
[scene classroom]
Alice: Hello!
"""
        system.load_script(script)
        
        assert len(system.state.nodes) == 2
        assert system.state.nodes[0].type == 'scene_change'
        assert system.state.nodes[1].type == 'dialogue'
    
    def test_start_dialogue(self):
        """Test starting dialogue"""
        system = DialogueSystem()
        script = "Alice: Hello!"
        system.load_script(script)
        system.start()
        
        assert system.is_active()
        assert system.get_current_speaker() == 'Alice'
    
    def test_advance_dialogue(self):
        """Test advancing dialogue"""
        system = DialogueSystem()
        script = """
Alice: First line
Bob: Second line
"""
        system.load_script(script)
        system.start()
        
        assert system.get_current_speaker() == 'Alice'
        system.advance()
        assert system.get_current_speaker() == 'Bob'
    
    def test_jump_to_label(self):
        """Test jumping to a label"""
        system = DialogueSystem()
        script = """
[label start]
Alice: First
[jump start]
"""
        system.load_script(script)
        system.start()
        
        # Should show "Alice: First"
        assert system.get_current_speaker() == 'Alice'
        assert system.get_current_text() == 'First'
    
    def test_choice_selection(self):
        """Test selecting a choice"""
        system = DialogueSystem()
        script = """
[choice]
- Option 1
  [jump label1]
- Option 2
  [jump label2]
[endchoice]
[label label1]
Alice: You chose 1
[label label2]
Bob: You chose 2
"""
        system.load_script(script)
        system.start()
        
        # Should be waiting for choice
        assert system.state.is_waiting_for_choice
        assert len(system.get_current_choices()) == 2
        
        # Select first option
        system.select_choice(0)
        
        # Should show Alice's line
        assert system.get_current_speaker() == 'Alice'
        assert 'chose 1' in system.get_current_text()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
