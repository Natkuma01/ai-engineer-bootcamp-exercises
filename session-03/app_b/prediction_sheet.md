# App B prediction sheet: 🤖 Sage

Name: Natalie (Shimin) Chan

**Predict before you run, so the run can prove you wrong.** A wrong prediction is a good result on this sheet, as long as you find the line you misread.

## 🔧 How this works

1. **Read and predict (12 minutes).** 
Open the files in `session-03/app_b`: start with `README.md`, then `settings.json`, `main.py`, `model.py` and `storage.py`. Write an answer on every "My prediction" line. Do not run the app yet, and do not ask an assistant.
3. **Compare (6 minutes).** Your instructor names two questions. Share your predictions for those.
4. **Run and score (12 minutes).** For each question, follow "How to check". Fill in "What happened" and "The line that explains it".

To run the app, type these two lines in the terminal:

```
cd session-03/app_b
python main.py
```

## 💯 Scoring

| For each question | Points |
| --- | --- |
| You wrote a prediction before running, and you checked it | 1 |
| You named the file and line that explains what happened | +2 |
| Your prediction was right | +1 |

A wrong prediction with the line named (3 points) beats a lucky guess (2 points). Aim for all six, each with its line named.

## 1. The empty message

You start the app and press Enter without typing anything. What appears on the screen? Is anything sent to the model?

- My prediction: Nothing send to the model. System display "(Type a message first.)"
- How to check: Run `python main.py`. Press Enter with nothing typed. Then type `quit`.
- What happened: The system request the user to input text
- The line that explains it (file and line number):
In main.py:31-33
```
if not user_text:
    print("Type a message first.")
    continue
```


## 2. The eighth turn

You send eight messages in one chat. On the eighth, how many messages in total does the app send to the model? Write a number.

- My prediction: 15 ~ 16 messages
- How to check: Run the app and send eight short messages (one word each is fine). After the eighth reply, read the line in square brackets: `[turn 8: sent ... messages, ...]`.
- What happened:16 messages
- The line that explains it (file and line number):

In model.py:36-27
 ```
recent_history = history[-(max_turns * 2 - 1):]
    return [system_message] + recent_history
 ```


## 3. What is saved, and when

What file does the app create? What is inside it? At what moment is it written? Is anything written when you quit?

- My prediction: a folder with all message history, file named by the session number
- How to check: Run the app and type `quit` straight away. Look in the `app_b` folder: is there anything new? Run it again, send one message, and look again. Open the new file. Type `quit` and see whether the file changed.
- What happened:
- The line that explains it (file and line number):

In main.py: 51
`save_session(settings, session_id, history)`

## 4. Where the personality comes from

Sage sounds encouraging. Which file and line would you change to make Sage sarcastic? Which lines of code turn that setting into the instructions the model receives?

- My prediction: ["persona"]
- How to check: Make your change, save the file, run the app, and send a message. Then put the file back the way it was (Ctrl+Z, or Cmd+Z on a Mac) and save.
- What happened:In settings.json, the ["assistant"]["persona"]["tone"]
- The line that explains it (file and line number):

In app_b/settings.JSON:6
`"tone": "encouraging and plain-spoken",`


## 5. A missing setting

In `settings.json`, line 16, change `"temperature"` to `"temperatur"`. The setting the code looks for is now missing. You run the app and send a message. What happens?

- My prediction: Error, system crashed
- How to check: Make the change, save, run the app, and send a message. Then undo the change and save.
- What happened: No affect, everything looks normal
- The line that explains it (file and line number):

In model.py:48
`temperature=settings["model"].get("temperature", 0.7),`

## 6. Another missing setting

In `settings.json`, line 6, change `"tone"` to `"tonee"`. You run the app and send a message. What happens? Is it the same as question 5?

- My prediction: Error, system crashed
- How to check: Make the change, save, run the app, and send two messages. Type `quit`. Then undo the change and save.
- What happened:
- Each message showed `Error (KeyError): 'tone'` with no reply. The app kept running, and after `quit` it showed `We talked for 2 turns.`
- The line that explains it (file and line number):


In model.py:28
`prompt += f"Your tone is {persona['tone']}.\n"`

In model.py:57-69
```
except Exception as error:
    print(f"\nError ({type(error).__name__}): {error}")
```

## My score

Total: ___ out of 24

## Part 2: Verdict (after the debrief)

Would you trust this app, fix it, or throw it out? Give two reasons, each with a file and a line number.

- My verdict: ✅ Trust it
- Reason 1 (file and line):

     The app reads max_turns and sends the system message with only the recent history, so the message count and token cost don't keep growing with every turn.
     
     📂 model.py:34-37
     
```
max_turns = settings["history"]["max_turns"]
recent_history = history[-(max_turns * 2 - 1):]
return [system_message] + recent_history
``` 
 
- Reason 2 (file and line):

    If a model call fails inside ask_model, the app prints the real error and lets the chat continue, so the user can see what went wrong.
    
    📂 model.py:57-60
    
```
except Exception as error:
print(f"\nError ({type(error).__name__}): {error}")
return None
```

## Part 3: The fix (studio)

Fix 1️⃣: Show the hidden error

- What I asked (paste your message to the assistant):

> Here is a function from my app. It hides every error: when the call fails, the user sees nothing. Change it so the real error is printed, and the chat still keeps going. Change only this function. Tell me what you changed and why.

- What changed (which lines, in your own words):

    📂 model.py:57-60
    
    I changed "except Exception:" to "except Exception as error:" so the app keeps the error details. I added a print line that shows the error type and message. It still returns None, so the chat keeps going.

- What I predicted would happen when I ran it:

    Display clear Error Message so user knows how to debug

- What happened:

    "tone" changed to -> "tonee", message showed `Error (KeyError): 'tone'` with no reply. The app kept running, and after I typed quit it showed `We talked for 2 turns.`



Fix 2️⃣: Limit the history 

- What I asked (paste your message to the assistant):

> Here is a function from my app. It sends the whole conversation to the model every time. My settings have a number at settings["history"]["max_turns"]. Change the function so it sends the system message first, and then only the most recent max_turns turns of the history. One turn is one user message and one assistant reply. Change only this function. Tell me what you changed and why.

- What changed (which lines, in your own words):
    📂 model.py:57-60
    the app now reads `max_turns` from the settings and keeps only the last `(max_turns * 2 - 1)` history messages. It uses 1 less than 2 per turn because the newest message has no reply yet. The system message is still sent first.


- What I predicted would happen when I ran it:

The message stop at the `max_turn` 

- What happened:

This fix works, the message count stopped at the `max_turn`. when I set `max_turn` to be `5`, it stopped at `10`. It keeps `5 x 2 - 1 = 9` history messages, `+ 1` system message, so totall is `10`.





## Hand it in

1. Click the Source Control icon on the left side of the editor.
2. Type a short message, such as "Session 3 prediction sheet".
3. Click **Commit**, then **Sync Changes**.
4. Post the link to your fork in Discord.
