Welcome to the 2026 whist bot competition
Overview:
All competitors will get access to the same repo. I recommend that you run server.py and three of the player.py just to check that everything runs then you can go into player.py and change its functions
to run these files download them then do py server.py this will start the server then in a new terminal to player.py for as many players as you want to test with

Paces to look at in player.py:
looks at the functions choose_bid and choose_card as those will be the functions that you want to change as on line 7 where you can set your own name


Rules: 
1) no AI written code this is a competition between friends and not between data centres
2) While there is no restriction on what language you can write your bot in it must be able to communicate with surfer.pie and all languages are only allowed their standard library's 
3) If your code acts in bad faith, (i.e. hogging computer resources, or trying to crash other players' bots) will be disqualified.


Ranking/scoring:
So I haven't made the ranking system yet so things are subject to change the general just if it will be is there will be multiple games played amongst every* combination of all parts in six player games of whist
In each game players will receive points based on their ranking and by how much they beat other players by
i.e. so for this game
Bob 100
Bill 99
Timmy 50
Jimmy 40
Jeff 1
Jonny -1
So 1st place will get the most points followed closely by 2nd place as they are only 1 point apart
But 2nd place will get much more then 3rd place as there is a big gap in points between the two of them
Then again 4th will be close in points to 3rd but as there is a bigger gap between them as compared to 1st and 2nd. 4th will get a bit less then 3rd
As both 5th and 6th are players that have tried and failed to go for zeroing out they will be punished badly
As 5th place is so far behind 4th place they will lose a lot of points
6th place will then get even less point then 5th place 
(Note if a player does manage to zero out then it will be the equivalent of the player getting the current highest score +10 so for this example of this game if jeff got 0 it would be counted at jeff getting 110)


Dead line/due date:
February 1, 2027
If most people haven't finished their bits then the due date will be extended 


Handing in your bot:
Make sure your bot can connect to server.py then send me your bot either over email or discord double check that it can still run and then your done 
Ill be running these bots on my laptop it is on windows 11 computer with python 3.11.5


Rules of whist:
this is trick base card game
every player gets a hand of size n of round r where the rounds are 
111111234567888888765432111111 for a 6 player game (so there is (3*p +12) round for p = number of player in the game)
so the first and last 6 rounds are a hand of 1 and the middle 6 round are hands or 8, all the round in between just count up or down depending on what half of the game it is on
i.e.
round 7 is a 2 card hand while round 19 is a 7 card hand round
at the start of each round every player “bids”, guesses how many trick from this hand they will win
note that aces are high and trump over powers every other card so a 2 of trump beats an ace of nontrump
also note that the 8 card rounds don’t have a trump and the 1 card rounds you don’t see your card but you see everyone else
after the biding step every player take turns playing card onto the table following the suit of the first card that was played in this trick or the trump suit (if there is one) and only if a player doesn’t have any cards of the starting suit and doesn’t have any trumps they can play any card but will lose the trick
points are as following 
if you make your bid you get bid+5
if you don’t make your bid then you get the difference between what you bid and what you made
i.e. 
if you bid 0 and won/make 0 you get 5 point
if you bid 4 and won/make 3 you lose 1 point
if you bid 4 and won/make 5 you lose 1 point
big note if you are the last player to bid in a round then your bid and only bid has a restricktion on it you can bid any number that doesn’t make the sum of everyones bids equal the number of card in your hand, this number your can't bid is given to you as "forbidden_bid"
i.e. 1
in a 4 card round, 4 player game. player 1 bids 1 player 2 bids 0 player 3 bids 1 then player 4 can't bid 2 as 1 + 0 + 1 +2 = 4 (the card number for that round)
i.e. 2
in a 4 card round, 4 player game. player 1 bids 1 player 2 bids 0 player 3 bids 4 then player 4 can bid what ever they like as 1 + 0 + 4 + x can never equal 4 (the number of card in the players hand at the start of the round)
There are 2 ways to win if you are the player with the most amount of point or if you end the game with 0 points (called zeroing out), in the case a player zeros out they win regardless of how many points any other player has do note that if you try to zero out and fail your rank will suffer badly