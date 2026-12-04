from faker import Faker
import random

fake = Faker('ru_RU')
Faker.seed(42)
random.seed(42)


clients = []
NUM_CLIENTS = 500

# Создание клиентов
for i in range(NUM_CLIENTS):
    client_id = i + 1
    client = {
        'client_id': client_id,
        'full_name': fake.name(),
        'email': fake.email(),
        'phone': fake.phone_number(),
        'address': fake.address().replace('\n', ', '),
        'birth_date': fake.date_of_birth(minimum_age=20, maximum_age=80),
        'registration_date': fake.date_between(start_date='-5y', end_date='today'),
        'segment': random.choice(['Mass', 'Premium', 'VIP']),
        'region': fake.region()
    }
    clients.append(client)

# ID клиентов для clients.
client_ids = [c['client_id'] for c in clients]


accounts = []
account_id_counter = 1

for client_id in client_ids:
    num_accounts = random.randint(1, 3)
    for _ in range(num_accounts):
        account = {
            'account_id': account_id_counter,
            'client_id': client_id,  # Связь с клиентом
            'account_type': random.choice(['Текущий', 'Сберегательный', 'Кредитный']),
            'currency': random.choice(['RUB', 'USD', 'EUR']),
            'open_date': fake.date_between(start_date='-3y', end_date='today'),
            'balance': round(random.uniform(0, 1_000_000), 2)
        }
        accounts.append(account)
        account_id_counter += 1

transactions = []
transaction_id_counter = 1

for account in accounts:
    num_transactions = random.randint(6, 14) # 5-15 транзакций на счёт
    for _ in range(num_transactions):
        trans_date = fake.date_between(start_date=account['open_date'], end_date='today')
        transaction = {
            'transaction_id': transaction_id_counter,
            'account_id': account['account_id'], # Связь со счётом
            'transaction_date': trans_date,
            'amount': round(random.uniform(100, 50_000), 2),
            'transaction_type': random.choice(['Пополнение', 'Списание', 'Перевод']),
            'description': fake.catch_phrase()
        }
        transactions.append(transaction)
        transaction_id_counter += 1

loans = []
payments = []
loan_id_counter = 1
payment_id_counter = 1

for client_id in client_ids:
    # Кредит у 40% клиентов
    if random.random() < 0.4:
        loan_date = fake.date_between(start_date='-2y', end_date='today')
        loan_amount = round(random.uniform(50_000, 2_000_000), 2)
        loan = {
            'loan_id': loan_id_counter,
            'client_id': client_id,
            'loan_amount': loan_amount,
            'interest_rate': round(random.uniform(5.0, 25.0), 1),
            'issue_date': loan_date,
            'term_months': random.choice([12, 24, 36, 60])
        }
        loans.append(loan)

        # Платежи по кредиту
        num_payments = random.randint(5, 8)
        for j in range(num_payments):
            # Платёж не может быть раньше выдачи кредита
            payment_date = fake.date_between(start_date=loan_date, end_date='today')

            # ЛОГИКА ПРОСРОЧКИ: у большинства 0 дней, у некоторых 1-90, у единиц >90
            overdue_roll = random.random()
            if overdue_roll < 0.75:
                days_overdue = 0
            elif overdue_roll < 0.95:
                days_overdue = random.randint(1, 90)
            else:
                days_overdue = random.randint(91, 365)

            payment = {
                'payment_id': payment_id_counter,
                'loan_id': loan_id_counter,
                'payment_date': payment_date,
                'amount': round(loan_amount / num_payments, 2),
                'days_overdue': days_overdue
            }
            payments.append(payment)
            payment_id_counter += 1
        loan_id_counter += 1


import csv

def save_to_csv(data, filename, headers):
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(data)

save_to_csv(clients, 'clients.csv', ['client_id', 'full_name', 'email', 'phone', 'address', 'birth_date', 'registration_date', 'segment', 'region'])
save_to_csv(accounts, 'accounts.csv', ['account_id', 'client_id', 'account_type', 'currency', 'open_date', 'balance'])
save_to_csv(transactions, 'transactions.csv', ['transaction_id', 'account_id', 'transaction_date', 'amount', 'transaction_type', 'description'])
save_to_csv(loans, 'loans.csv', ['loan_id', 'client_id', 'loan_amount', 'interest_rate', 'issue_date', 'term_months'])
save_to_csv(payments, 'payment.csv', ['payment_id', 'loan_id', 'payment_date', 'amount', 'days_overdue'] )