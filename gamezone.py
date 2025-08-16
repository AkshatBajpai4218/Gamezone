from flask import Flask, render_template, request, session, redirect, url_for, jsonify
import random

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'

# Home Page
@app.route('/')
def welcome():
    return render_template('wlcm.html')

# Register Page
@app.route('/form', methods=['GET', 'POST'])
def form_register():
    if request.method == 'POST':
        # Here, you would process the registration data (e.g., save to database or session)
        return redirect(url_for('game'))  # Redirecting to the games page after registration
    return render_template('register.html')

# Games Page
@app.route('/games')
def game():
    return render_template('games.html')

# Word Rescue Game
words = ["galaxy", "treasure", "journey", "halloween", "kangaroo"]
@app.route('/wordrescue', methods=['GET', 'POST'])
def word_rescue():
    if request.method == 'GET':
        word = random.choice(words)
        attempts = 4
        guessed = ["_" for _ in word]
        return render_template('wordrescue.html', word=word, attempts=attempts, guessed=' '.join(guessed))
    
    word = request.form['word']
    guessed = list(request.form['guessed'].split())
    attempts = int(request.form['attempts'])
    guess = request.form['guess']
    if guess in word:
        for i in range(len(word)):
            if word[i] == guess:
                guessed[i] = guess
    else:
        attempts -= 1
    
    if '_' not in guessed:
        result = f"Congratulations you found the word: {word}"
        return render_template('wordrescue.html', guessed=' '.join(guessed), attempts=attempts, word=word, result=result)
    elif attempts == 0:
        result = f"Game Over! The word was: {word}"
        return render_template('wordrescue.html', guessed=' '.join(guessed), attempts=attempts, word=word, result=result)
    else:
        return render_template('wordrescue.html', guessed=' '.join(guessed), attempts=attempts, word=word)

# Rock Paper Scissors Game
def bot_choice():
    return random.choice(['Rock', 'Paper', 'Scissor'])

def who_won(bot_choice, choice):
    if (bot_choice == 'Rock' and choice == 'Paper') or (bot_choice == 'Paper' and choice == 'Scissor') or (bot_choice == 'Scissor' and choice == 'Rock'):
        return 1  # User wins
    elif (bot_choice == 'Rock' and choice == 'Scissor') or (bot_choice == 'Paper' and choice == 'Rock') or (bot_choice == 'Scissor' and choice == 'Paper'):
        return 0  # Bot wins
    else:
        return -1  # Draw

@app.route('/rockpaperscissor', methods=['GET'])
def rock_paper_scissor():
    choice = request.args.get('choice')  # Get the choice from the query parameters
    if choice:
        botchoice = bot_choice()  # Bot's random choice
        win = who_won(botchoice, choice)  # Determine the winner
        return render_template('result.html', win=win, choice=choice, botchoice=botchoice)
    return render_template('rockpaperscissor.html')

# Tic Tac Toe Game
@app.route("/tictactoe", methods=["GET", "POST"])
def playgame():
    if 'board' not in session:  # Initialize session for each user
        session['board'] = [""] * 9
        session['turn'] = "X"
        session['winner'] = None

    if request.method == "POST":
        index = int(request.form["value"])
        if session['board'][index] == "" and session['winner'] is None:
            session['board'][index] = session['turn']
            check_winner()
            session['turn'] = "O" if session['turn'] == "X" else "X"

    session.modified = True  # Mark session as modified
    return render_template("tictactoe.html", board=session['board'], turn=session['turn'], winner=session['winner'])

def check_winner():
    win_conditions = [
        (0, 1, 2), (3, 4, 5), (6, 7, 8),  # Rows
        (0, 3, 6), (1, 4, 7), (2, 5, 8),  # Columns
        (0, 4, 8), (2, 4, 6)  # Diagonals
    ]
    for condition in win_conditions:
        a, b, c = condition
        if session['board'][a] == session['board'][b] == session['board'][c] and session['board'][a] != "":
            session['winner'] = session['board'][a]
            return
    if "" not in session['board']:
        session['winner'] = "Draw"

@app.route("/replay")
def replay():
    session['board'] = [""] * 9
    session['turn'] = "X"
    session['winner'] = None
    return redirect(url_for("playgame"))

# Number Guessing Game
@app.route('/number', methods=['GET', 'POST'])
def number():
    message = ""
    
    # Initialize the number_to_guess and attempts if they don't exist in session
    if 'number_to_guess' not in session:
        session['number_to_guess'] = random.randint(1, 100)  # Set a new random number to guess
    if 'attempts' not in session:
        session['attempts'] = 5  # Set the number of attempts

    if request.method == 'POST':
        # Handle guess or decision to play again or return to the main menu
        if 'play_again' in request.form:  # Check if the user wants to play again
            session['number_to_guess'] = random.randint(1, 100)
            session['attempts'] = 5
            message = "Let's play again! Make your guess."
        elif 'main_menu' in request.form:  # If the user wants to return to the main menu
            return redirect('/games')  # Redirect to the main menu (you can change this to the actual main page URL)
        else:
            try:
                guess = int(request.form['guess'])  # Convert the input guess to integer
                if guess < 1 or guess > 100:
                    message = "Please enter a number between 1 and 100."
                else:
                    session['attempts'] -= 1  # Decrease attempts after each guess

                    # Check if guess is correct, too low, or too high
                    if guess < session['number_to_guess']:
                        message = "Too low! Try again."
                    elif guess > session['number_to_guess']:
                        message = "Too high! Try again."
                    elif guess == session['number_to_guess']:
                        message = "Correct! Well done!"
                        session['number_to_guess'] = random.randint(1, 100)  # Reset the number after correct guess
                        session['attempts'] = 5  # Reset attempts after correct guess

                    # Check if attempts are over
                    if session['attempts'] == 0:
                        message = f"Game over! The correct number was {session['number_to_guess']}"
        # Return the template with the necessary data
            except ValueError:
                message = "Please enter a valid number."
    return render_template('number.html', message=message, attempts=session['attempts'])



if __name__ == '__main__':
    app.run(debug=True)