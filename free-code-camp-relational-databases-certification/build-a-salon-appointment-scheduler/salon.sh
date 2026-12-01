#!/bin/bash

echo -e "\n~~~~~ MY SALON ~~~~~\n"
echo -e "Welcome to My Salon, how can I help you?\n"

PSQL="psql -q --username=freecodecamp --dbname=salon -t --no-align -c"

show_services() {
  SERVICES="$($PSQL "select service_id, name from services order by service_id")"

  echo "$SERVICES" | while IFS="|" read SERVICE_ID NAME
  do
  echo "$SERVICE_ID) $NAME"
  done
}

show_services

read SERVICE_ID_SELECTED

FIND_SERVICE_BY_INPUT="$($PSQL "select name from services where service_id = $SERVICE_ID_SELECTED")"

while [[ -z $FIND_SERVICE_BY_INPUT ]]
do
  echo -e "\nI could not find that service. What would you like today?"
  show_services

  read SERVICE_ID_SELECTED
  FIND_SERVICE_BY_INPUT="$($PSQL "select name from services where service_id = $SERVICE_ID_SELECTED")"
done

echo -e "\nWhat's your phone number?"
read CUSTOMER_PHONE

TARGETTED_CUSTOMER="$($PSQL "select name from customers where phone = '$CUSTOMER_PHONE'")"

# does not exists
if [[ -z $TARGETTED_CUSTOMER ]]
then
  echo -e "\nI don't have a record for that phone number, what's your name?"
  read CUSTOMER_NAME
  TARGETTED_CUSTOMER=$CUSTOMER_NAME

  NEW_CUSTOMER_ID="$($PSQL "insert into customers(name,phone) values('$CUSTOMER_NAME','$CUSTOMER_PHONE') returning customer_id")"
fi

echo -e "\nWhat time would you like your $FIND_SERVICE_BY_INPUT, $TARGETTED_CUSTOMER?"

read SERVICE_TIME
$($PSQL "insert into appointments(customer_id, service_id, time) values($NEW_CUSTOMER_ID, $SERVICE_ID_SELECTED, '$SERVICE_TIME')")

echo -e "\nI have put you down for a $FIND_SERVICE_BY_INPUT at $SERVICE_TIME, $CUSTOMER_NAME."