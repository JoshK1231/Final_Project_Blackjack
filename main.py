"""Blackjack games main program"""
import blackjack
#TODO figure out how I want to store player info
"""I am trying to think of a way to store these scores without entering your name, as blackjack does not ask for player names"""
def main():
    balance = blackjack.buy_in()

    while balance >= 5:
        deck = blackjack.make_deck()
        players_hand = []
        dealers_hand = []
        while True:
            try:
                bet = float(input("Enter your bet: $"))
                if bet >= 5 and bet <= balance:
                    break
                else:
                    print("Bet must be at least $5 and cannot exceed your total balance")
            except ValueError:
                print("Please enter an amount above 5 dollars within your total balance")
        players_hand = blackjack.deal_deck(deck, players_hand)
        dealers_hand = blackjack.deal_deck(deck, dealers_hand)


        players_hand =blackjack.players_turn(deck, players_hand, dealers_hand)


        if blackjack.count_hand(players_hand) <= blackjack.BLACKJACK:
            dealers_hand = blackjack.dealers_turn(deck, dealers_hand)

        print ("Players hand:", players_hand)
        print ("Dealers hand:", dealers_hand)

        score = blackjack.calculate_score(players_hand, dealers_hand)

        players_score = blackjack.count_hand(players_hand)
        dealers_score = blackjack.count_hand(dealers_hand)

        if players_score > blackjack.BLACKJACK:
            balance -= bet
        elif dealers_score > blackjack.BLACKJACK:
            balance += bet
        elif players_score > dealers_score:
            balance += bet
        elif players_score < dealers_score:
            balance -= bet

        print(f"Balance: ${balance:.2f}")

        if balance >= 5:
            choice = input("Place a bet of at least $5 to keep playing yes?no: ").lower()
            if choice != "yes":
                break
        else:
            print("You must have a balance of at least $5 to play.")
    

    print(f"Balance: ${balance:.2f}")
           
main()
    