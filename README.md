# Stock Trading Telegram Bot

A Python-based Telegram bot for managing a stock trading system through a simple interactive interface. The application uses PostgreSQL for data persistence and SQLAlchemy for database operations.

## Features

### Investor Management
- Register investors
- View all investors
- Search investors by ID
- Update investor information
- Delete investors

### Stock Management
- Add stocks
- List available stocks
- Search stocks by ID
- Update stock information
- Delete stocks

### Order Management
- Create Buy and Sell orders
- View all orders
- Search orders
- Filter orders by investor or stock
- Update and delete pending orders

### Trade Management
- Register trades
- View all trades
- Search trades by ID
- View trades associated with an order
- Calculate total trade amounts

### Additional Features
- Telegram user authentication
- Automatic order matching
- Order status management
- Input validation
- PostgreSQL database integration

## Technologies

- Python 3.12
- Telegram Bot API
- pyTelegramBotAPI
- PostgreSQL
- Neon Database
- SQLAlchemy
- Alembic
- python-dotenv
- uv
- pytest

## Project Structure

```text
bot/
├── app/
│   ├── config/
│   ├── database/
│   ├── handlers/
│   ├── keyboards/
│   ├── models/
│   ├── repositories/
│   ├── services/
│   ├── utils/
│   └── main.py
├── migrations/
├── tests/
├── .env
├── .env.example
├── alembic.ini
├── main.py
├── pyproject.toml
├── README.md
└── test_bot.py
```

## Installation

### 1. Clone the repository

```bash
git clone YOUR_REPOSITORY_URL
cd bot
```

### 2. Install dependencies

```bash
uv sync
```

### 3. Configure environment variables

Create a `.env` file in the project root:

```env
BOT_TOKEN=your_telegram_bot_token
DATABASE_URL=your_postgresql_connection_string
AUTHORIZED_USER_IDS=123456789
```

Replace the example values with your actual credentials.

`AUTHORIZED_USER_IDS` accepts multiple Telegram user IDs separated by commas.

### 4. Run database migrations

```bash
uv run alembic upgrade head
```

### 5. Start the bot

```bash
uv run python3 -m app.main
```

## Running Tests

Run the test suite:

```bash
uv run pytest -v
```

Individual tests can also be executed:

```bash
uv run python3 -m tests.test_investor_service
uv run python3 -m tests.test_stock_service
uv run python3 -m tests.test_order_service
uv run python3 -m tests.test_trade_service
uv run python3 -m tests.test_matching_engine
uv run python3 -m tests.test_auto_matching
```

## Database Schema

The application uses four main entities:

| Entity | Description |
|---|---|
| Investors | Stores investor information |
| Stocks | Stores stock and market information |
| Orders | Stores Buy and Sell orders |
| Trades | Stores executed transactions |

### Relationships

- One investor can create multiple orders.
- One stock can have multiple orders.
- Each trade connects one Buy order and one Sell order.

## Architecture

The project follows a layered architecture:

- **Handlers:** Process Telegram messages and user interactions.
- **Keyboards:** Provide interactive Telegram menus.
- **Services:** Implement business logic and validation.
- **Repositories:** Handle database queries and CRUD operations.
- **Models:** Define SQLAlchemy database entities.
- **Database:** Manage connections and sessions.

## Security

- Telegram users are restricted using an authorized user ID list.
- Credentials are stored in environment variables.
- The `.env` file should never be committed to Git.

## Scope

This project focuses on basic stock trading operations, CRUD functionality, Telegram bot interaction, and automatic order matching. It is an educational project and is not intended for real-world financial trading.

## License

This project is available for educational and personal use.