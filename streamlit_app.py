import streamlit as st
import blackjack
import data_store


def render_card(card):
    """Render a card tuple (rank, suit) as a nice HTML visual card."""
    rank, suit = card
    if rank == "Hidden":
        return '<div style="display: inline-block; width: 60px; height: 90px; background: #2c3e50; color: white; border-radius: 8px; border: 2px solid #1a252f; text-align: center; line-height: 90px; font-weight: bold; font-size: 20px; margin: 4px; box-shadow: 2px 2px 6px rgba(0,0,0,0.3);">🂠</div>'
    
    suit_symbols = {
        "Spades": "♠",
        "Clubs": "♣",
        "Hearts": "♥",
        "Diamonds": "♦"
    }
    symbol = suit_symbols.get(suit, suit)
    color = "red" if suit in ["Hearts", "Diamonds"] else "black"
    
    # Abbreviate face cards if needed
    rank_display = rank
    if rank == "Jack": rank_display = "J"
    elif rank == "Queen": rank_display = "Q"
    elif rank == "King": rank_display = "K"
    elif rank == "Ace": rank_display = "A"

    return f'<div style="display: inline-block; width: 65px; height: 95px; background: white; color: {color}; border-radius: 8px; border: 2px solid #bdc3c7; text-align: left; padding: 4px; margin: 4px; box-shadow: 2px 2px 6px rgba(0,0,0,0.2); font-family: sans-serif;"><div style="font-size: 14px; font-weight: bold;">{rank_display}</div><div style="font-size: 28px; text-align: center; margin-top: 10px;">{symbol}</div></div>'


def render_hand(hand):
    """Render a list of cards as HTML cards."""
    html_cards = "".join([render_card(c) for c in hand])
    st.markdown(f'<div style="margin-bottom: 10px;">{html_cards}</div>', unsafe_allow_html=True)




st.title("♠️ Blackjack ♣️")

# Initialize session state variables if they don't exist yet
if "balance" not in st.session_state:
    st.session_state.balance = 100.0  # Default starting balance
if "game_stage" not in st.session_state:
    st.session_state.game_stage = "BETTING"  # Stages: 'BETTING', 'PLAYING', 'ROUND_OVER'
if "deck" not in st.session_state:
    st.session_state.deck = []
if "players_hand" not in st.session_state:
    st.session_state.players_hand = []
if "dealers_hand" not in st.session_state:
    st.session_state.dealers_hand = []
if "bet" not in st.session_state:
    st.session_state.bet = 5.0
if "current_game_id" not in st.session_state:
    st.session_state.current_game_id = None

if "message" not in st.session_state:
    st.session_state.message = ""
if "session_token" not in st.session_state:
    from datetime import datetime
    st.session_state.session_token = f"Session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"


# Sidebar to show player balance
st.sidebar.header("Player Stats")
st.sidebar.write(f"**Balance:** ${st.session_state.balance:.2f}")


# --- STAGE 1: BETTING ---
if st.session_state.game_stage == "BETTING":
    st.subheader("Place Your Bet")
    
    if st.session_state.balance < 5.0:
        st.error("You don't have enough balance ($5 minimum) to keep playing!")
        if st.button("Reset Balance to $100"):
            st.session_state.balance = 100.0
            st.rerun()
    else:
        bet_amount = st.number_input(
            "Enter your bet ($):",
            min_value=5.0,
            max_value=float(st.session_state.balance),
            value=min(5.0, st.session_state.balance),
            step=1.0
        )
        
        if st.button("Deal Cards"):
            from datetime import datetime
            st.session_state.current_game_id = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            data_store.create_game_log({
                "game_id": st.session_state.current_game_id,
                "session_token": st.session_state.session_token,
                "timestamp": datetime.now().isoformat(),
                "bet": bet_amount,
                "status": "IN_PROGRESS"
            })
            st.session_state.bet = bet_amount
            st.session_state.deck = blackjack.make_deck()
            st.session_state.players_hand = []
            st.session_state.dealers_hand = []
            
            st.session_state.players_hand = blackjack.deal_deck(st.session_state.deck, st.session_state.players_hand)
            st.session_state.dealers_hand = blackjack.deal_deck(st.session_state.deck, st.session_state.dealers_hand)
            
            if blackjack.count_hand(st.session_state.players_hand) == blackjack.BLACKJACK:
                st.session_state.game_stage = "ROUND_OVER"
                st.session_state.message = "Blackjack! You got 21!"
                st.session_state.balance += st.session_state.bet * 1.5
            else:
                st.session_state.game_stage = "PLAYING"
                st.session_state.message = "Your turn: Hit or Stand?"
            st.rerun()

# --- STAGE 2: PLAYING (HIT / STAND) ---
if st.session_state.game_stage == "PLAYING":
    st.subheader("Game in Progress")
    st.info(st.session_state.message)

    col1, col2 = st.columns(2)
    
    with col1:
        st.write("### Your Hand")
        render_hand(st.session_state.players_hand)
        st.write(f"**Score:** {blackjack.count_hand(st.session_state.players_hand)}")
        
    with col2:
        st.write("### Dealer's Hand")
        # Show dealer's first card and a hidden card during player's turn
        visible_dealer = [st.session_state.dealers_hand[0], ("Hidden", "Card")]
        render_hand(visible_dealer)
        st.write(f"**Visible Score:** {blackjack.count_hand([st.session_state.dealers_hand[0]])}")

    col_hit, col_stand = st.columns(2)
    with col_hit:
        if st.button("Hit"):
            st.session_state.players_hand.append(st.session_state.deck.pop())
            p_score = blackjack.count_hand(st.session_state.players_hand)
            if p_score > blackjack.BLACKJACK:
                st.session_state.game_stage = "ROUND_OVER"
                st.session_state.message = f"Busted! You got {p_score}. Dealer wins."
                st.session_state.balance -= st.session_state.bet
            st.rerun()
            
    with col_stand:
        if st.button("Stand"):
            # Dealer's turn
            st.session_state.dealers_hand = blackjack.dealers_turn(st.session_state.deck, st.session_state.dealers_hand)
            
            p_score = blackjack.count_hand(st.session_state.players_hand)
            d_score = blackjack.count_hand(st.session_state.dealers_hand)
            
            st.session_state.game_stage = "ROUND_OVER"
            
            outcome = ""
            if d_score > blackjack.BLACKJACK:
                st.session_state.message = f"Dealer busted with {d_score}! You win!"
                st.session_state.balance += st.session_state.bet
                outcome = "WIN"
            elif p_score > d_score:
                st.session_state.message = f"You got {p_score}, Dealer got {d_score}. You win!"
                st.session_state.balance += st.session_state.bet
                outcome = "WIN"
            elif p_score < d_score:
                st.session_state.message = f"You got {p_score}, Dealer got {d_score}. Dealer wins."
                st.session_state.balance -= st.session_state.bet
                outcome = "LOSS"
            else:
                st.session_state.message = f"It's a tie! Both got {p_score}."
                outcome = "TIE"

            if st.session_state.current_game_id:
                data_store.update_game_log(st.session_state.current_game_id, {
                    "status": outcome,
                    "player_score": p_score,
                    "dealer_score": d_score,
                    "final_balance": st.session_state.balance
                })
            st.rerun()

# --- STAGE 3: ROUND OVER / SUMMARY ---
if st.session_state.game_stage == "ROUND_OVER":
    st.subheader("Round Over")
    st.success(st.session_state.message)
    
    st.write("### Final Hands")
    st.write("**Your Hand:**")
    render_hand(st.session_state.players_hand)
    st.write(f"**Score:** {blackjack.count_hand(st.session_state.players_hand)}")
    
    st.write("**Dealer's Hand:**")
    render_hand(st.session_state.dealers_hand)
    st.write(f"**Score:** {blackjack.count_hand(st.session_state.dealers_hand)}")
    
    col_next, col_quit = st.columns(2)
    with col_next:
        if st.session_state.balance >= 5.0:
            if st.button("Play Next Round", key="btn_next_round"):
                st.session_state.game_stage = "BETTING"
                st.rerun()
        else:
            st.error("Balance is below $5. Game Over!")
            if st.button("Restart with $100", key="btn_restart_100"):
                st.session_state.balance = 100.0
                st.session_state.game_stage = "BETTING"
                st.rerun()
                
    with col_quit:
        if st.button("Quit / Reset Game", key="btn_quit_reset"):
            from datetime import datetime
            st.session_state.session_token = f"Session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            st.session_state.balance = 100.0
            st.session_state.game_stage = "BETTING"
            st.rerun()

# Sidebar Game History Grouped by Session
st.sidebar.markdown("---")
st.sidebar.subheader("Game History")
if st.sidebar.checkbox("Show Past Game Logs", key="show_past_game_logs"):
    logs = data_store.show_game_log()
    if logs:
        sessions = {}
        for log in logs:
            token = log.get("session_token", "Legacy_Session")
            sessions.setdefault(token, []).append(log)
            
        session_keys = list(sessions.keys())
        selected_session = st.sidebar.selectbox("Select Player / Session", session_keys, index=len(session_keys)-1)
        
        st.sidebar.write(f"### {selected_session}")
        st.sidebar.json(sessions[selected_session])
    else:
        st.sidebar.write("No game logs yet.")

        if st.button("Quit / Reset Game", key="btn_quit_reset"):
            st.session_state.balance = 100.0
            st.session_state.game_stage = "BETTING"
            st.rerun()

# Sidebar Game History
st.sidebar.markdown("---")
st.sidebar.subheader("Game History")
if st.sidebar.checkbox("Show Past Game Logs"):
    logs = data_store.show_game_log()
    if logs:
        st.sidebar.json(logs[-5:])  # Show last 5 games
    else:
        st.sidebar.write("No game logs yet.")

    
    # Update sidebar balance representation
    st.sidebar.write(f"**Updated Balance:** ${st.session_state.balance:.2f}")
    
    if st.button("Play Next Round", key="btn_play_next_round"):
        st.session_state.game_stage = "BETTING"
        st.rerun()


