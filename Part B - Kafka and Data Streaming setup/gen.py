import mysql.connector
import random
from datetime import datetime, timedelta

# Database connection details
DB_HOST = 'localhost'  # Change if hosted elsewhere
DB_USER = 'test'  # Your MySQL username
DB_PASSWORD = '1234'  # Your MySQL password
DB_NAME = 'hadoop'  # Your database name

# Lab and department details
labs = ['ai_lab', 'cse_lab', 'mech_lab', 'chemistry_lab', 'physics_lab']
subjects = ['AI', 'CSE', 'Mech', 'Chemistry', 'Physics']

# Time settings
start_hour = 8  # Start at 08:00 AM
end_hour = 20  # End at 08:00 PM

# Define possible participant ranges based on subject type
subject_participants = {
    'AI': (20, 50),       # Higher for AI labs
    'CSE': (15, 40),      # High for CSE labs
    'Mech': (10, 30),     # Medium for Mech
    'Chemistry': (5, 15), # Low for Chemistry
    'Physics': (8, 20),   # Medium-low for Physics
}

# Generate random time intervals (10 to 20 seconds) to add variability
def get_random_interval():
    return timedelta(seconds=random.randint(10, 20))

# Randomly assign classes to different labs at different times for each day
def get_daily_schedule():
    schedule = {}
    for hour in range(start_hour, end_hour):
        random_lab = random.choice(labs)  # Different lab for the hour
        random_subject = random.choice(subjects)  # Different subject every hour
        duration = random.randint(1, 3)  # Class duration between 1 to 3 hours
        schedule[hour] = {'lab': random_lab, 'subject': random_subject, 'duration': duration}
    return schedule

# Generate human count dynamically based on subject and hour
def get_human_count(subject, hour):
    base_count = random.randint(*subject_participants[subject])

    # Add natural fluctuations
    fluctuation = random.randint(-5, 5)
    human_count = max(0, base_count + fluctuation)

    # Add occasional spikes or dips with 10% probability
    if random.random() < 0.10:
        spike_factor = random.choice([0.5, 2, 3, -1])
        human_count = max(0, int(human_count * spike_factor))

    return human_count

# Generate data for all labs and cameras with variable schedules per day
def generate_data_for_day(current_date):
    data = []
    daily_schedule = get_daily_schedule()
    
    start_time = datetime.combine(current_date, datetime.min.time()) + timedelta(hours=start_hour)
    end_time = datetime.combine(current_date, datetime.min.time()) + timedelta(hours=end_hour)

    current_time = start_time
    while current_time <= end_time:
        current_hour = current_time.hour
        if current_hour in daily_schedule:
            lab_info = daily_schedule[current_hour]
            lab = lab_info['lab']
            subject = lab_info['subject']
            duration = lab_info['duration']
            
            # Generate class duration dynamically for 1-3 hours
            if start_hour <= current_hour < current_hour + duration <= end_hour:
                for cam in range(1, 4):  # 3 cameras per lab
                    device_id = f"camera_{cam:02d}"
                    human_count = get_human_count(subject, current_hour)
                    timestamp = current_time.isoformat()  # ISO 8601 format
                    data.append((lab, device_id, timestamp, human_count))
                    
        # Add random interval between 10 to 20 seconds
        current_time += get_random_interval()

    return data

# Insert data into the database
def insert_data(data):
    try:
        # Connect to MySQL database
        connection = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME
        )
        cursor = connection.cursor()

        # Insert query
        insert_query = """
        INSERT INTO human_counts (lab_id, device_id, time_stamp, human_count)
        VALUES (%s, %s, %s, %s)
        """

        # Insert data in batches of 1000 records for better performance
        batch_size = 1000
        for i in range(0, len(data), batch_size):
            batch = data[i:i + batch_size]
            cursor.executemany(insert_query, batch)
            connection.commit()

        print(f"{len(data)} rows inserted successfully.")
    except mysql.connector.Error as e:
        print(f"Error: {e}")
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

# Generate and insert data for the current week (Monday to Sunday)
start_date = datetime(2025, 3, 24)  # Monday of the week
end_date = start_date + timedelta(days=6)  # Sunday of the same week

# Loop through each day of the week
current_date = start_date
while current_date <= end_date:
    print(f"Generating data for {current_date.strftime('%Y-%m-%d')}...")
    data = generate_data_for_day(current_date)
    insert_data(data)
    current_date += timedelta(days=1)

print("Data generation for the entire week completed successfully.")
