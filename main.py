"""Blackjack games main program"""
import blackjack
import data_store

def main():
    balance = blackjack.buy_in()

    games = data_store.show_game_log()
    game_id = max((game.get("game_id", 0)for game in games), default = 0) + 1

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
                    data_store.log_validation_error(f"Bet too high/low")
            except ValueError:
                print("Please enter an amount above 5 dollars within your total balance")
                data_store.log_validation_error("Letter or symbol entered")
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
            outcome = "loss"
        elif dealers_score > blackjack.BLACKJACK:
            balance += bet
            outcome = "win"
        elif players_score > dealers_score:
            balance += bet
            outcome ="win"
        elif players_score < dealers_score:
            balance -= bet
            outcome = "loss"
        else:
            outcome = "tie"

        print(f"Balance: ${balance:.2f}")


        game_log = {
            "game_id": game_id,
            "balance": balance,
            "outcome": outcome
        }
        data_store.create_game_log(game_log)

        if balance >= 5:
            while True:
                choice = input("Place a bet of at least $5 to keep playing yes/no: ").lower()

                if choice == "yes":
                    break
                elif choice == "no":
                    return
                else:
                    print("Please enter yes/no")
                    data_store.log_validation_error("Did not enter yes/no")
            
        
    

    print(f"Balance: ${balance:.2f}")
           
main()
    