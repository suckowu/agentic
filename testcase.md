File taxi_transfer.csv containes table taxi_transfer, Comment: Short distance transfer statistics of taxi trips between cities and the elapsed time of the transfer. 

tansfer_id, Primary Key, Data Type: NUMBER, Comment: sequential number serving as primary key for table
pickup_city, Data Type: VAHRACHR2(100), Comment: start city of a taxt transfer
dropoff_city, Data Type: VAHRACHR2(100), Comment: end or destination city of a taxi transfer
transfer_time, Data Type: NUMBER, Comment: The elapsed time in minutes of the taxi transfer from start city to destinazion city.

File airplane_transfer.csv contains table airplane_transfer, Comment: Long distance transfer statistics of airplane trips between cities and the elapsed time of the transfer. 

tansfer_id, Primary Key, Data Type: NUMBER, Comment: sequential number serving as primary key for table
departure_city, Data Type: VAHRACHR2(100), Comment: departure airport
arrival_city, Data Type: VAHRACHR2(100), Comment: arrival city
transfer_time, Data Type: NUMBER, Comment: The elapsed time in hours of the airplane transfer from start city to destinazion city.