from langchain_core.messages import HumanMessage, AIMessage
from pathlib import Path
import json

class ConversationMemory:
    def __init__(self, file_path, max_turn =  4):
        self.file_path =  Path(file_path)
        self.max_turn = max_turn
        self.history = []
        self.load_history() # load all persisted memory
    
    # Check File exists or not, if file does not exists then return blank array.
    # If file exists, load that file with JSON
    # Json each object contains role and content.
    # So based on Role Human or AI, add data into history attribute.
    def load_history(self):
        is_file_exists =  self.file_path.exists()
        is_file_non_empty = self.file_path.stat().st_size > 0
        
        if is_file_exists and is_file_non_empty:
            with open(self.file_path, 'r', encoding="utf-8") as file:
                data = json.load(file)
                
            for message in data:
                if message['role'] == 'human':
                    self.history.append(HumanMessage(content=message['content']))
                else:
                    self.history.append(AIMessage(content=message['content']))
            
            # Keep only the latest N turns
            self.history = self.history[-(self.max_turn * 2):]
            
        else:
            self.history = []
            
    def get_history(self):
        return self.history
    
    def add_interactions(self, question, answer):
          self.history.append(HumanMessage(content=question))
          self.history.append(AIMessage(content=answer))
          
          # now we have to keep only max turns in memory
          # multiplied by 2 because we have to keep 4 pairs of question and its answer.
          last_n_turns = (self.max_turn * 2)
          self.history = self.history[-last_n_turns:]
          self.save_history()
          
    def save_history(self):
        # create a data variables contains all messages of history.
        # Convert history messages into human and ai objects.
        data = [
            {
                'role': 'human' if isinstance(message, HumanMessage) else 'ai',
                'content': message.content
            }  for message in self.history
        ]
        # Now write this data into JSON file
        with open(self.file_path, "w", encoding="utf-8") as file:
          json.dump(data, file, indent=4, ensure_ascii=False) # automatically converts the Python object into JSON format and writes it to the file.
    
    def clear_history(self):
        self.history = []
        self.save_history()