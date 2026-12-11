init 0 python:
    class Evidence_Collection_Player:

        def __init__(self):
            self.player_score = 0
            self.wrong_tools_used = 0
            self.wrong_answers = 0
            self.using_tools_at_wrong_time = 0
            self.contaminated_evidence = 0
            self.touching_evid_with_no_gloves = 0
            self.wrong_gloves = 0
            self.tools_used_at_wrong_object = 0
        
        def player_used_toolds_at_wrong_object(self):
            self.tools_used_at_wrong_object += 1
        
        def player_used_wrong_tool(self):
            self.wrong_tools_used += 1
        
        def player_had_wrong_answers(self):
            self.wrong_answers += 1
        
        def player_used_tools_at_wrong_time(self):
            self.using_tools_at_wrong_time += 1
    
        def player_contaminated_evidence(self):
            self.contaminated_evidence += 1
        
        def player_with_no_gloves(self):
            self.touching_evid_with_no_gloves += 1
        
        def player_wearing_wrong_gloves(self):
            self.wrong_gloves += 1
        
        def reset_mistakes(self):
            self.player_score = 0
            self.wrong_tools_used = 0
            self.wrong_answers = 0
            self.using_tools_at_wrong_time = 0
            self.contaminated_evidence = 0
            self.touching_evid_with_no_gloves = 0
            self.wrong_gloves = 0
            self.tools_used_at_wrong_object = 0