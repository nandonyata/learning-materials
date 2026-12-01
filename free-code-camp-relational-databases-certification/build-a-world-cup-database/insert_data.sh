#! /bin/bash

if [[ $1 == "test" ]]
then
  PSQL="psql --username=postgres --dbname=worldcuptest -t --no-align -c"
else
  PSQL="psql --username=freecodecamp --dbname=worldcup -t --no-align -c"
fi

# Do not change code above this line. Use the PSQL variable above to query your database.

{
  read -r # Reads and discards the header line
  while IFS="," read -r year round winner opponent winner_goals opponent_goals
  do
    WINNER_IS_EXISTS=$($PSQL "select count(*) from teams where name = '$winner';")

    OPPONENT_IS_EXISTS=$($PSQL "select count(*) from teams where name = '$opponent';")

    if ! [[ $WINNER_IS_EXISTS -gt 0 ]]
    then
      $PSQL "insert into teams(name) values('$winner')"
    fi

    if ! [[ $OPPONENT_IS_EXISTS -gt 0 ]]
    then
      $PSQL "insert into teams(name) values('$opponent')"
    fi

    WINNER_ID=$($PSQL "select team_id from teams where name = '$winner'")
    OPPONENT_ID=$($PSQL "select team_id from teams where name = '$opponent'")

    if ! [[ -z $WINNER_ID && -z $OPPONENT_ID ]]
    then
      $PSQL "insert into games(year, round, winner_id, opponent_id, winner_goals, opponent_goals) values($year, '$round', $WINNER_ID, $OPPONENT_ID, $winner_goals, $opponent_goals)";
    fi

  done
} < games.csv