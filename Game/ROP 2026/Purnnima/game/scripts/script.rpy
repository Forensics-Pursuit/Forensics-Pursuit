# define l = Character(name=("Lex Machina"), image="lex", dynamic=False)
# define s = Character(name=("Steve"), image="steve", dynamic=False)
# define j = Character(name=("Judge"), image="navya", dynamic=False)

default player_fname = ""
default player_lname = ""
default player_prefix = ""
default reminder_pressed = False
default answered_first_question = False
default switch_cases = False
default tutorial_skipped = False  # Fixed with "default"
default context_history = []
default unintelligible_count = 0
default mentioned_truths = set()
default voir_dire_question_count = 0 
default voir_dire_mentioned = set()
default first_question_generated = False
default voir_dire_retries = 0
default ai_question = ""
default user_answer = ""
default qualification_score = 0


label courtroom_start:
    $ store.can_open_map = False
    hide screen wait_for_map
    hide screen world_map
    $ load_court_room_data()
    
    $ context_history = []
    $ unintelligible_count = 0
    $ mentioned_truths = set()
    $ voir_dire_question_count = 0
    $ qualification_score = 0
    $ first_question_generated = False
    $ answered_first_question = False
    $ crime_scene_evidence.reset_inventory()
    $ selected_inventory = crime_scene_evidence

    scene bg spec
    $ Steve.show_mood(Mood.TALK)
    $ Steve.icon_image = "images/Sprites/side steve normal2.png"
    Steve.character "Welcome to the courtroom. My name is Steve, and I'll be guiding you through your preparation before you deliver expert testimony!"
    Steve.character "Let's reflect on the case so far."

    # TODO: Replace Steve's current description of the case with your own.

    Steve.character "Andy Brian was found deceased inside an abandoned residence at 796 Richmond Street, Toronto, ON, B0H 1R0."
    Steve.character "The fire was first reported by a neighbour, who contacted emergency services after noticing smoke and flames coming from the property next door. " 
    Steve.character "Although the residence was abandoned, it was known that people experiencing homelessness sometimes entered the building for shelter. "
    Steve.character "Several observations suggested that the fire may have been suspicious, and a full fire investigation was requested. " 
    Steve.character "Investigators identified an empty room containing a carpet as the area of origin and collected fire debris samples from the carpet and floor. "
    Steve.character "Laboratory analysis detected ignitable liquid residue consistent with a light-to-medium petroleum distillate in the carpet and floor samples."
    Steve.character "Expert testimony will focus on the scene examination, evidence collection, and laboratory findings."
    Steve.character "Now that you are familiar with the case, let's get you ready to testify as an expert witness!"
    Steve.character "Would you like me to go through the tutorial? Or should we get straight to selecting your preferences?"
    $ Steve.hide_character()

    menu:
        "Would you like to do the tutorial, or skip to selecting your preferences?"
        "Let's do the tutorial first":
            $ tutorial_skipped = False
            jump tutorial_start
        "Let's get straight to selection":
            $ tutorial_skipped = True
            jump specialty_menu


label tutorial_start:
    $ Steve.hide_character()
    $ Steve.show_mood(Mood.NORMAL)
    $ Steve.icon_image = "images/Sprites/side steve normal.png"
    Steve.character "Don't worry, this is not a real court, and there currently are no stakes involved. It is simply a training simulation intended to help you practice!"
    $ Steve.hide_character()
    $ Steve.show_mood(Mood.TALK)
    $ Steve.icon_image = "images/Sprites/side steve normal2.png"
    Steve.character "Let's choose your forensic specialty."
    $ Steve.hide_character()
    $ Steve.show_mood(Mood.TALK)
    $ Steve.icon_image = "images/Sprites/side steve normal2.png"
    Steve.character "As an expert witness, your role is to analyze and present evidence within the scope of your expertise." 
    Steve.character "Your duty to the court is to present objective information that will help the triers of fact make a decision."
    $ Steve.hide_character()
    $ Steve.show_mood(Mood.THINK)
    $ Steve.icon_image = "images/Sprites/side steve paper.png"
    Steve.character "The specialty you select will determine the area of expertise and the aspects of the case that you will have to testify for. Please review your options carefully!"
    $ Steve.hide_character()
    jump specialty_menu


label specialty_menu:
    python:
        import json
        
        # Load the JSON data
        file_path = renpy.loader.transfn("jsons/courtroom.json")
        with open(file_path, "r") as f:
            specialties_data = json.load(f)
        
        # Create menu items list
        menu_items = []
        for item in specialties_data:
            specialty = item["specialty"]
            capitalized = specialty.capitalize()
            menu_items.append((capitalized, specialty))
        
        # Show the menu
        result = renpy.display_menu([(display_text, value) for display_text, value in menu_items])
        
        # Set the chosen specialty and proceed
        chosen_specialty = result

    call screen specialty_exploration_screen(chosen_specialty)


label tutorial_lex_diff:
    scene bg spec
    $ Steve.show_mood(Mood.NORMAL)
    $ Steve.icon_image = "images/Sprites/side steve normal.png"
    show screen open_inv
    $ enable_evidence(get_specialty(persistent.specialty))
    Steve.character "Great choice! On the left, you'll see the evidence button. Click this button if you want to refresh your memory about the aspects of the case you are testifying for!"
    Steve.character "If you want to read the item description, click the info button on the item."
    Steve.character "Now, there's just one more thing before you step into court."
    $ Steve.hide_character()
    $ Steve.show_mood(Mood.TALK)
    $ Steve.icon_image = "images/Sprites/side steve normal2.png"
    Steve.character "Inside the courtroom, you'll be examined by Lex Machina, a mock trial lawyer."
    $ Steve.hide_character()
    $ Steve.show_mood(Mood.NORMAL)
    $ Steve.icon_image = "images/Sprites/side steve normal.png"
    Steve.character "Depending on your selection, Lex will take on one of two roles—either as the prosecution or the defense."
    $ Steve.hide_character()
    $ Steve.show_mood(Mood.THINK)
    $ Steve.icon_image = "images/Sprites/side steve paper.png"
    Steve.character "If you choose prosecution, Lex will act as the Crown attorney. This is the easier option as you will be providing examination-in-chief." 
    Steve.character "As a prosecutor, Lex's goal is to establish the truth and ensure your testimony is clear, credible, and useful to the court." 
    Steve.character "In this difficulty, if you miss something important, Lex may prompt you to clarify or expand on your findings."
    $ Steve.hide_character()
    $ Steve.show_mood(Mood.TALK)
    $ Steve.icon_image = "images/Sprites/side steve normal2.png"
    Steve.character "If you choose defense, Lex will act as the defense attorney. This is the harder option."
    $ Steve.hide_character()
    $ Steve.show_mood(Mood.NORMAL)
    $ Steve.icon_image = "images/Sprites/side steve normal.png"
    Steve.character "A defense lawyer's priority is to advocate for their client, the accused, within the bounds of the law to test the strength of the crown's case." 
    Steve.character "They may challenge you and your findings, perhaps even working to discredit your testimony." 
    Steve.character "Expect Lex to challenge you with leading or loaded questions, and other cross-examination techniques designed to undermine your credibility." 
    Steve.character "You'll need to stay composed, justify your conclusions, and ensure your testimony remains admissible."
    $ Steve.hide_character()
    $ Steve.show_mood(Mood.NORMAL)
    $ Steve.icon_image = "images/Sprites/side steve normal.png"
    Steve.character "Choose wisely! Your decision will shape the difficulty of your examination."
    $ Steve.hide_character()
    $ Steve.show_mood(Mood.THINK)
    $ Steve.icon_image = "images/Sprites/side steve paper.png"
    Steve.character "Once you've made your selection, the court room awaits! I'll be seeing you after your trial. Good luck!"
    hide screen inventory
    hide screen open_inv
    jump difficulty_selection 


label difficulty_selection:    
    if tutorial_skipped:
        $ enable_evidence(get_specialty(persistent.specialty))

    menu:
        "Prosecution":
            $ LEX_DIFFICULTY = "prosecution"
            $ unplayed_difficulty = "defense"
            $ difficulty_instructions = "You are a prosecutor examining an expert witness. Your goal is to ensure justice is served, so guide them through clear, thorough testimony that strengthens the case. Use clarifying questions, prompt for completeness, walk the expert through their answer and help them exclude possibilities. In this difficulty, if the player misses something important, prompt them to clarify or expand on your findings."
            jump lex_intro
        "Defense":
            $ LEX_DIFFICULTY = "defense"
            $ unplayed_difficulty = "prosecution"
            $ difficulty_instructions = "You are a defense attorney cross-examining an expert witness. Your primary objective is to strategically discredit their testimony and create doubt about their conclusion because you need to defend the accused. Use aggressive but legally appropriate tactics, such as leading questions, loaded questions, and challenges to their expertise, methodology, and conclusions. Cast doubt by pointing out errors or inconsistencies to the judge to make your point. NEVER HELP THE WITNESS"
            jump lex_intro


label lex_intro:
    scene bg interview
    show screen open_inv
    "A figure walks into the room, wearing a crisp suit and carrying a briefcase."
    $ Lex.show_mood(Mood.NORMAL)
    $ Lex.icon_image = "images/Sprites/side lex normal3.png"
    Lex.character "Hello, my name is Lex Machina. I'll be examining you as an expert witness for this case."
    Lex.character "Could you please state your first and last name for the court?"
    $ Lex.hide_character()
    hide screen inventory
    hide screen open_inv
    call screen nameyourself
   

label lex_intro2:
    show screen open_inv
    $ Lex.show_mood(Mood.NORMAL)
    $ Lex.icon_image = "images/Sprites/side lex normal3.png"
    Lex.character "Thank you, [player_prefix] [player_lname]." 
    Lex.character "Before we start, let me introduce you to the Judge presiding over this case, Justice Mathur."
    $ Lex.hide_character()
    $ Navya.show_mood(Mood.TALK)
    $ Navya.icon_image = "images/Sprites/side navya talk.png"
    Navya.character "Nice to meet you, [player_prefix] [player_lname]! Since this is not a real case, I will not be making any verdicts today, but I will be evaluating your testimony with Lex."
    $ Navya.hide_character()
    $ Navya.show_mood(Mood.TALK)
    $ Navya.icon_image = "images/Sprites/side navya talk.png"
    Navya.character "In a real courtroom the lawyers would conduct a voir dire before allowing an expert to testify." 
    Navya.character "This is where they ask you questions to determine whether you truly have the knowledge, skills, and experience to be considered an expert in your field."
    $ Navya.hide_character()
    $ Navya.show_mood(Mood.TALK)
    $ Navya.icon_image = "images/Sprites/side navya talk.png"
    Navya.character "A voir dire can be quite detailed, so for this training, we'll go through a shorter version." 
    Navya.character "Lex will ask a few questions to establish your expertise; consider it a warm-up before taking the stand." 
    Navya.character "Answer honestly and clearly, just as you would in a real court!"
    $ Navya.hide_character()
    $ Lex.show_mood(Mood.NORMAL)
    $ Lex.icon_image = "images/Sprites/side lex normal3.png"
    Lex.character "I believe you've chosen to testify as an expert in [persistent.specialty]. Very well, let's proceed."
    $ selected_specialty = get_specialty(persistent.specialty)
    $ current_question = ""
    jump generate_voir_dire_question


label generate_voir_dire_question:
    if voir_dire_question_count < 5:
        $ categories = ["educational experience", "professional experience", "prior testimony", "projects and studies", "conflicts of interest"]
        $ current_category = categories[voir_dire_question_count]

        # Generate qualification question tailored for AI assessment
        $ prompt_template = f"""Generate a voir dire question about the expert's qualifications, specific to {current_category}. Ask the single question directly, and expect a concise answer that directly addresses the question. Do not instruct the player beyond that.
        For professional experience, create high-level questions only such as experience teaching, or performing lab work. Remember that the player will respond in a concise manner, so ensure the questions expect concise. Do not mention the case AT ALL"""

        $ ai_question = generate_response(prompt_template, include_evidence_context=False)
        $ current_question = ai_question

        $ responses = split_string(ai_question)
        $ say_responses(responses)
        $ context_history.append(f"Voir Dire ({current_category.capitalize()}): {ai_question}")

        # Showing Current Question on Reminder Screen:
        $ persistent.reminder_text = current_question  # Set reminder text here
        
        jump ask_voir_dire_question
        
    else:
        jump evaluate_voir_dire_result


label ask_voir_dire_question:
    
    show screen reminder  # Reminder Screen should be defined with a proper label for text
    $ user_answer = renpy.input("Your response here:")
    $ context_history.append(f"User: {user_answer}")
    hide screen reminder
    
    # # AI Evaluation - Focus only on the stated category
    $ ai_evaluation = generate_response(
        f"""Evaluate the following response to the voir dire question. Question: {current_question}. Response: {user_answer}. The question pertains to the expert's {current_category}.
        Remember, the player will respond concisely, so please keep the threshold for adequate responses low and expect concise answers. DO not expect the player to literally cite their research articles. Topic and content and publishing is good enough. For professional experience, as long as they mention experience in their field, not even relevant to the case, its good enough.
        If the player says Yes for being asked if they have testified before, thats good enough. If the player says only no for conflict of interest, that is also good enough
        Analyze the response and respond with ONLY three options:
        - Respond with ONLY 'Thank you, let's move on' if the response is valuable and answers the question being asked for {current_category}.
        - Respond with 'Inadequate, please provide more details or relevant qualifications about your {current_category}' and *explicitly state* what details are needed to improve the answer
        - Respond with ONLY 'Hmm, interesting.' if the player outright denies something or openly says something opposite to what is expected, and clarification is not required (examples are player saying no published works in the field, or never testified before, or no professional experience, or yes to conflicts of interest)
        Be concise. DO NOT MENTION THE CASE AT ALL""",
        include_evidence_context=False
    )
    
    python:
        response = ["".join(char for char in ai_evaluation.split('$')[0])]

    $ say_responses(response)
    $ context_history.append(f"AI Evaluation: {ai_evaluation}")

    if "thank you, let's move on" in ai_evaluation.lower():
        $ qualification_score += 1
    
    elif "inadequate, please provide more details" in ai_evaluation.lower():
        # Clarification Attempt - Extract from AI response
        $ clarification_question = extract_clarification_question(ai_evaluation)

        $ persistent.reminder_text = clarification_question  
        show screen reminder
        $ user_clarification = renpy.input("Your response here:")
        $ context_history.append(f"User Clarification: {user_clarification}")
        hide screen reminder

        # Evaluate Clarification ONLY on the Stated Category
        $ ai_clarification_evaluation = generate_response(
            f"""Evaluate the following *clarification* to the voir dire question. Original Question: {current_question}. Original Response: {user_answer}. Clarification Question: {clarification_question}. Clarification Response: {user_clarification}.
            The question asks if the expert meets requirements:

            Provide an answer telling the player if their response was sufficient or insufficient and why. If the answer is sufficient, please say exactly 'That is a sufficient response.' """,
            include_evidence_context=False
        )

        $ responses = split_string(ai_clarification_evaluation)
        $ say_responses(responses)
        $ context_history.append(f"AI Clarification Evaluation: {ai_clarification_evaluation}")

        if "that is a sufficient response" in ai_clarification_evaluation.lower():
            $ Lex.icon_image = "images/Sprites/side lex normal3.png"
            Lex.character "Thank you for clarifying."
            $ qualification_score += 1

        else:
            $ Lex.icon_image = "images/Sprites/side lex normal2.png"
            Lex.character "That is still insufficient, but let's move on."
        
    elif "hmm, interesting." in ai_evaluation.lower():
        pass

    else:
        $ Lex.icon_image = "images/Sprites/side lex what.png"
        Lex.character "I wasn't able to evaluate that response. Please answer the question again."
        jump ask_voir_dire_question
    
    jump next_voir_dire_question


label next_voir_dire_question:
    $ voir_dire_question_count += 1
    jump generate_voir_dire_question


label evaluate_voir_dire_result:
    if qualification_score >= 3:
        show screen achievement_banner(f"You've been qualified as an expert witness! Score: {qualification_score}")
        $ Lex.show_mood(Mood.NORMAL, left)
        $ Lex.icon_image = "images/Sprites/side lex happy.png"
        $ Navya.show_mood(Mood.TALK, right)
        Lex.character "Your Honour, I have no further voir dire questions for the witness."
        hide navya talk
        $ Navya.hide_character()
        $ Navya.show_mood(Mood.NORMAL, right)
        $ Navya.icon_image = "images/Sprites/side navya normal1.png"
        Navya.character "The court finds [player_prefix] [player_lname] qualified to testify for this case. Lex, you may begin examining your witness."
        $ Lex.hide_character()
        $ Navya.hide_character()
        $ Lex.show_mood(Mood.NORMAL)
        $ Lex.icon_image = "images/Sprites/side lex normal3.png"
        Lex.character "Thank you, your honour. Let's proceed."
        $ Lex.hide_character()
        jump generate_first_question
    else:
        show screen achievement_banner(f"You are not qualified as an expert witness. Try again. score: {qualification_score}")
        $ Lex.show_mood(Mood.NORMAL, left)
        $ Lex.icon_image = "images/Sprites/side lex happy.png"
        $ Navya.show_mood(Mood.TALK, right)
        Lex.character "Your Honour, I have no further questions for the witness."
        $ Navya.hide_character()
        $ Navya.show_mood(Mood.NORMAL, right)
        $ Navya.icon_image = "images/Sprites/side navya judgement.png"
        Navya.character "Based on the voir dire examination, the court finds you unqualified to testify as an expert witness. I recommend working on your qualifications, and trying again."
        hide navya judgement
        $ Lex.hide_character()
        jump game_over

        
#########################


label generate_first_question:
    if not first_question_generated:
        $ ai_first_question = sanitize_for_renpy(generate_response("Generate the first question about the evidence in the case, based on the expert's chosen specialty."))
        $ first_question_generated = True
    
    $ Lex.show_mood(Mood.NORMAL, center)
    $ Lex.icon_image = "images/Sprites/side lex normal3.png"
    $ answered_first_question = True
    $ responses = split_string(ai_first_question)
    $ say_responses(responses)
    $ context_history.append(f"AI: {ai_first_question}")

    jump interview_loop


label interview_loop:
    while True:
        show screen reminder
        $ user_prompt = renpy.input("Your answer here:")

        # Track mentioned truth bases
        python:
            specialty = get_specialty(persistent.specialty)
            for evidence in specialty.evidence:
                for truth in evidence.truth_base:
                    if truth.lower() in user_prompt.lower():
                        mentioned_truths.add(truth.lower())

        $ all_truths = create_all_truths_set(persistent.specialty)
        if mentioned_truths.issuperset(all_truths):
            $ Lex.icon_image = "images/Sprites/side lex happy.png"
            Lex.character "I have no further questions, Your Honour."
            jump interview_end
        
        if user_prompt.lower() in ["exit", "quit", "stop"]:
            $ Lex.icon_image = "images/Sprites/side lex happy.png"
            Lex.character "Thank you for your time, [player_prefix] [player_lname]. This concludes the interview."
            return
        $ context_history.append(f"User: {user_prompt}")


        $ ai_response = generate_response("Generate a question for the user, and if they have previously provided unintelligible responses, remind them to stay on track and provide valuable responses for the court.")
        $ responses = split_string(ai_response)
        $ reminder_pressed = False
        hide screen reminder
        $ reminder_pressed = False
        $ say_responses(responses)
        $ context_history.append(f"AI: {ai_response}")

        python:
            if "i have no further questions, your honour" in ai_response.lower(): 
                renpy.jump("interview_end")

        if "QUALIFICATION: UNQUALIFIED" in ai_response:
            jump game_over
        if "unintelligible response" in ai_response:
            $ unintelligible_count += 1
            if unintelligible_count >= 3:
                $ Lex.icon_image = "images/Sprites/side lex what.png"
                Lex.character "I'm sorry, this examination cannot continue due to the repeated unintelligible responses. Your honour, I would like to move to disqualify the witness."
                jump game_over
            elif "examination cannot continue" in ai_response.lower():
                jump game_over
            else:
                jump interview_loop
        else:
            $ unintelligible_count = 0
    return


label game_over:
    scene bg gameover
    $ Lex.hide_character()
    "The examination has been terminated because you were deemed unqualified to testify as an expert witness."
    "Please select \"Restart\" to try again."
    ##screen buttons
    
    menu:
        "Restart":
            $ answered_first_question = False
            jump start
        "Quit":
            $ renpy.quit()

python:
    if LEX_DIFFICULTY == "prosecution":
        unplayed_difficulty = "defense"
    elif LEX_DIFFICULTY == "defense":
        unplayed_difficulty = "prosecution"
    else:
        unplayed_difficulty = "error"


label interview_end:
    scene bg interview
    $ Lex.show_mood(Mood.NORMAL)
    $ Lex.icon_image = "images/Sprites/side lex normal3.png"
    Lex.character "Thank you for your time, [player_prefix] [player_lname]."
    $ Lex.hide_character()
    $ Navya.show_mood(Mood.NORMAL)
    $ Navya.icon_image = "images/Sprites/side navya judgement.png"
    Navya.character "Thank you, Lex. [player_prefix] [player_fname] [player_lname], you may leave the court room. You will receive your evaluation outside with your supervisor."
    $ Navya.hide_character()
    $ Lex.hide_character()
    python:
        try:
            global crime_scene_evidence
            case_details = crime_scene_evidence.get_item_by_name("Casefile")
            case_details = case_details.description
            all_truths = create_all_truths_set(persistent.specialty)
            full_transcript = "\n".join(context_history)
            evaluation_prompt = (
                f"Evaluate the expert witness testimony based on the following transcript:\n\n{full_transcript}\n\n"
                f"The expert testified as a {persistent.specialty} in {case_details}.\n\n"
                f"All the truth bases they needed to say are:\n\n{all_truths}\n\n"
                f"Evaluate the testimony considering these grading criteria in mind:\n\n{grading_criteria}\n\n"
                f"Generate 3-5 bullet points that explain the evaluation and give a total score out of 100 based on the grading criteria by saying exactly 'Score: X'. Try to use the user's exact words to explain why you have your feedback."
            )
            evaluation_response = generate_response(evaluation_prompt)
            score_match = re.search(r"Score: (\d+)", evaluation_response)
            if score_match:
                score = int(score_match.group(1))
                eval_comments = re.sub(r"Score: \d+", "", evaluation_response).strip()
            else:
                score = 0
                eval_comments = "Score not found in evaluation."

            renpy.store.eval_comments = evaluation_response
            renpy.store.score = score  

            print(f"EVAL COMMENTS:\n{renpy.store.eval_comments}")
            print(f"SCORE:\n{renpy.store.score}")

        except Exception as e:
            renpy.store.eval_comments = f"Error: {str(e)}"
            renpy.store.score = 0

    scene bg spec
    hide screen inventory
    hide screen open_inv
    $ Steve.show_mood(Mood.NORMAL)
    $ Steve.icon_image = "images/Sprites/side steve normal.png"
    
    Steve.character "Welcome back, [player_fname]! In just a second, Lex and the Judge will return with any feedback they have for you."
    $ Steve.hide_character()
    $ Steve.show_mood(Mood.TALK)
    $ Steve.icon_image = "images/Sprites/side steve normal2.png"
    Steve.character "After you receive your feedback, I encourage you to testify again for the [unplayed_difficulty] to get the full court room experience."
    $ Steve.hide_character()
    $ Steve.show_mood(Mood.NORMAL)
    $ Steve.icon_image = "images/Sprites/side steve normal.png"
    Steve.character "You can also choose a whole new case and specialty and start again! The choice is yours!"
    #ADD FOOTSTEPS SOUND HERE HEHEHE
    $ Steve.hide_character()
    $ Steve.show_mood(Mood.NORMAL)
    $ Steve.icon_image = "images/Sprites/side steve normal.png"
    Steve.character "Oh! Sounds like Lex and the Judge are about to join us. Don't worry, I'm sure you did great!"
    $ Steve.hide_character()
    jump evaluation_sec


label evaluation_sec:
    scene bg spec
    $ Lex.show_mood(Mood.NORMAL)
    $ Lex.icon_image = "images/Sprites/side lex normal3.png"
    Lex.character "Hello, Steve. [player_prefix] [player_lname], are you ready to receive your evaluation?"
    $ Lex.hide_character()
    call screen evaluation_screen                                                                                

label ending_0:
    scene bg spec
    call screen credits_lol
