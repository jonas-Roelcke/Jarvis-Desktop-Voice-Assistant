"""
ULTRON Finance Tracker Module
Portfolio-Tracking, Aktien, Krypto und Budget-Verwaltung

Author: Jonas Roelcke / Atticus AI
"""

import os
import json
import requests
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any, Tuple
from dataclasses import dataclass, asdict, field
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP


# =============================================================================
# DATA CLASSES
# =============================================================================

@dataclass
class Asset:
    """Ein Asset (Aktie, Krypto, etc.)"""
    symbol: str
    name: str
    asset_type: str  # 'stock', 'crypto', 'etf', 'bond'
    quantity: float
    average_cost: float
    currency: str = "EUR"
    
    @property
    def total_cost(self) -> float:
        return self.quantity * self.average_cost
    
    def to_dict(self) -> dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Asset':
        return cls(**data)


@dataclass
class Transaction:
    """Eine Transaktion"""
    id: str
    asset_symbol: str
    transaction_type: str  # 'buy', 'sell', 'dividend', 'split'
    quantity: float
    price: float
    fees: float = 0.0
    date: datetime = field(default_factory=datetime.now)
    notes: str = ""
    
    @property
    def total(self) -> float:
        if self.transaction_type == 'buy':
            return (self.quantity * self.price) + self.fees
        elif self.transaction_type == 'sell':
            return (self.quantity * self.price) - self.fees
        return self.quantity * self.price
    
    def to_dict(self) -> dict:
        return {
            **asdict(self),
            'date': self.date.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Transaction':
        data['date'] = datetime.fromisoformat(data['date'])
        return cls(**data)


@dataclass
class Budget:
    """Ein Budget"""
    name: str
    limit: float
    spent: float = 0.0
    period: str = "monthly"  # 'daily', 'weekly', 'monthly', 'yearly'
    category: str = "Allgemein"
    start_date: datetime = field(default_factory=datetime.now)
    
    @property
    def remaining(self) -> float:
        return self.limit - self.spent
    
    @property
    def percentage_used(self) -> float:
        if self.limit == 0:
            return 0
        return (self.spent / self.limit) * 100
    
    def to_dict(self) -> dict:
        return {
            **asdict(self),
            'start_date': self.start_date.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Budget':
        data['start_date'] = datetime.fromisoformat(data['start_date'])
        return cls(**data)


@dataclass
class StockQuote:
    """Aktienkurs"""
    symbol: str
    price: float
    change: float
    change_percent: float
    high: float
    low: float
    volume: int
    timestamp: datetime


# =============================================================================
# MARKET DATA API
# =============================================================================

class MarketDataAPI:
    """Holt Marktdaten von verschiedenen APIs"""
    
    def __init__(self):
        self.alpha_vantage_key = os.getenv("ALPHA_VANTAGE_API_KEY")
        self.finnhub_key = os.getenv("FINNHUB_API_KEY")
        self.coingecko_base = "https://api.coingecko.com/api/v3"
    
    def get_stock_quote(self, symbol: str) -> Optional[StockQuote]:
        """Holt Aktienkurs"""
        # Versuche verschiedene APIs
        
        # 1. Yahoo Finance (kostenlos, aber rate-limited)
        quote = self._get_yahoo_quote(symbol)
        if quote:
            return quote
        
        # 2. Alpha Vantage (braucht API Key)
        if self.alpha_vantage_key:
            quote = self._get_alpha_vantage_quote(symbol)
            if quote:
                return quote
        
        return None
    
    def _get_yahoo_quote(self, symbol: str) -> Optional[StockQuote]:
        """Yahoo Finance Quote"""
        try:
            url = f"https://query1.finance.yahoo.com/v7/finance/quote?symbols={symbol}"
            response = requests.get(url, timeout=10, headers={
                "User-Agent": "Mozilla/5.0"
            })
            
            if response.status_code == 200:
                data = response.json()
                result = data.get('quoteResponse', {}).get('result', [])
                
                if result:
                    q = result[0]
                    return StockQuote(
                        symbol=symbol,
                        price=q.get('regularMarketPrice', 0),
                        change=q.get('regularMarketChange', 0),
                        change_percent=q.get('regularMarketChangePercent', 0),
                        high=q.get('regularMarketDayHigh', 0),
                        low=q.get('regularMarketDayLow', 0),
                        volume=q.get('regularMarketVolume', 0),
                        timestamp=datetime.now()
                    )
        except Exception as e:
            print(f"Yahoo Finance error: {e}")
        
        return None
    
    def _get_alpha_vantage_quote(self, symbol: str) -> Optional[StockQuote]:
        """Alpha Vantage Quote"""
        try:
            url = f"https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol={symbol}&apikey={self.alpha_vantage_key}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                q = data.get('Global Quote', {})
                
                if q:
                    return StockQuote(
                        symbol=symbol,
                        price=float(q.get('05. price', 0)),
                        change=float(q.get('09. change', 0)),
                        change_percent=float(q.get('10. change percent', '0%').replace('%', '')),
                        high=float(q.get('03. high', 0)),
                        low=float(q.get('04. low', 0)),
                        volume=int(q.get('06. volume', 0)),
                        timestamp=datetime.now()
                    )
        except Exception as e:
            print(f"Alpha Vantage error: {e}")
        
        return None
    
    def get_crypto_quote(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Holt Kryptokurs von CoinGecko"""
        try:
            # Map common symbols to CoinGecko IDs
            symbol_map = {
                'BTC': 'bitcoin',
                'ETH': 'ethereum',
                'DOGE': 'dogecoin',
                'ADA': 'cardano',
                'SOL': 'solana',
                'XRP': 'ripple',
                'DOT': 'polkadot',
                'AVAX': 'avalanche-2',
                'MATIC': 'matic-network',
                'LINK': 'chainlink'
            }
            
            coin_id = symbol_map.get(symbol.upper(), symbol.lower())
            
            url = f"{self.coingecko_base}/simple/price?ids={coin_id}&vs_currencies=eur,usd&include_24hr_change=true&include_24hr_vol=true&include_market_cap=true"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if coin_id in data:
                    return {
                        'symbol': symbol.upper(),
                        'price_eur': data[coin_id].get('eur', 0),
                        'price_usd': data[coin_id].get('usd', 0),
                        'change_24h': data[coin_id].get('eur_24h_change', 0),
                        'volume_24h': data[coin_id].get('eur_24h_vol', 0),
                        'market_cap': data[coin_id].get('eur_market_cap', 0)
                    }
        except Exception as e:
            print(f"CoinGecko error: {e}")
        
        return None
    
    def get_market_summary(self) -> Dict[str, Any]:
        """Holt Marktübersicht (wichtige Indizes)"""
        indices = {
            '^GDAXI': 'DAX',
            '^GSPC': 'S&P 500',
            '^DJI': 'Dow Jones',
            '^IXIC': 'NASDAQ',
            '^FTSE': 'FTSE 100'
        }
        
        summary = {}
        for symbol, name in indices.items():
            quote = self._get_yahoo_quote(symbol)
            if quote:
                summary[name] = {
                    'price': quote.price,
                    'change': quote.change,
                    'change_percent': quote.change_percent
                }
        
        return summary


# =============================================================================
# PORTFOLIO MANAGER
# =============================================================================

class PortfolioManager:
    """Verwaltet das Investment-Portfolio"""
    
    def __init__(self, storage_path: str = None):
        self.storage_path = Path(storage_path or os.path.expanduser("~/.ultron/portfolio"))
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        self.assets_file = self.storage_path / "assets.json"
        self.transactions_file = self.storage_path / "transactions.json"
        
        self.assets: Dict[str, Asset] = {}
        self.transactions: List[Transaction] = []
        self.market_api = MarketDataAPI()
        
        self._load()
    
    def _load(self):
        """Lädt Portfolio-Daten"""
        if self.assets_file.exists():
            try:
                with open(self.assets_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.assets = {k: Asset.from_dict(v) for k, v in data.items()}
            except Exception as e:
                print(f"Fehler beim Laden der Assets: {e}")
        
        if self.transactions_file.exists():
            try:
                with open(self.transactions_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.transactions = [Transaction.from_dict(t) for t in data]
            except Exception as e:
                print(f"Fehler beim Laden der Transaktionen: {e}")
    
    def _save(self):
        """Speichert Portfolio-Daten"""
        try:
            with open(self.assets_file, 'w', encoding='utf-8') as f:
                json.dump({k: v.to_dict() for k, v in self.assets.items()}, f, indent=2)
            
            with open(self.transactions_file, 'w', encoding='utf-8') as f:
                json.dump([t.to_dict() for t in self.transactions], f, indent=2)
        except Exception as e:
            print(f"Fehler beim Speichern: {e}")
    
    def _generate_transaction_id(self) -> str:
        return f"tx_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.transactions)}"
    
    # --- Trading Operations ---
    
    def buy(
        self,
        symbol: str,
        quantity: float,
        price: float,
        name: str = None,
        asset_type: str = "stock",
        fees: float = 0.0,
        notes: str = ""
    ) -> Transaction:
        """Kauft ein Asset"""
        symbol = symbol.upper()
        
        # Erstelle oder aktualisiere Asset
        if symbol in self.assets:
            asset = self.assets[symbol]
            # Berechne neuen Durchschnittspreis
            total_quantity = asset.quantity + quantity
            total_cost = (asset.quantity * asset.average_cost) + (quantity * price)
            asset.average_cost = total_cost / total_quantity
            asset.quantity = total_quantity
        else:
            self.assets[symbol] = Asset(
                symbol=symbol,
                name=name or symbol,
                asset_type=asset_type,
                quantity=quantity,
                average_cost=price
            )
        
        # Erstelle Transaktion
        transaction = Transaction(
            id=self._generate_transaction_id(),
            asset_symbol=symbol,
            transaction_type="buy",
            quantity=quantity,
            price=price,
            fees=fees,
            notes=notes
        )
        self.transactions.append(transaction)
        
        self._save()
        return transaction
    
    def sell(
        self,
        symbol: str,
        quantity: float,
        price: float,
        fees: float = 0.0,
        notes: str = ""
    ) -> Optional[Transaction]:
        """Verkauft ein Asset"""
        symbol = symbol.upper()
        
        if symbol not in self.assets:
            return None
        
        asset = self.assets[symbol]
        if quantity > asset.quantity:
            return None
        
        # Aktualisiere oder entferne Asset
        asset.quantity -= quantity
        if asset.quantity <= 0:
            del self.assets[symbol]
        
        # Erstelle Transaktion
        transaction = Transaction(
            id=self._generate_transaction_id(),
            asset_symbol=symbol,
            transaction_type="sell",
            quantity=quantity,
            price=price,
            fees=fees,
            notes=notes
        )
        self.transactions.append(transaction)
        
        self._save()
        return transaction
    
    # --- Portfolio Analysis ---
    
    def get_portfolio_value(self) -> Dict[str, Any]:
        """Berechnet den Portfoliowert"""
        total_value = 0.0
        total_cost = 0.0
        positions = []
        
        for symbol, asset in self.assets.items():
            # Hole aktuellen Preis
            if asset.asset_type == 'crypto':
                quote = self.market_api.get_crypto_quote(symbol)
                current_price = quote['price_eur'] if quote else asset.average_cost
            else:
                quote = self.market_api.get_stock_quote(symbol)
                current_price = quote.price if quote else asset.average_cost
            
            current_value = asset.quantity * current_price
            cost_basis = asset.quantity * asset.average_cost
            profit_loss = current_value - cost_basis
            profit_loss_percent = ((current_price / asset.average_cost) - 1) * 100 if asset.average_cost > 0 else 0
            
            positions.append({
                'symbol': symbol,
                'name': asset.name,
                'type': asset.asset_type,
                'quantity': asset.quantity,
                'average_cost': asset.average_cost,
                'current_price': current_price,
                'current_value': current_value,
                'cost_basis': cost_basis,
                'profit_loss': profit_loss,
                'profit_loss_percent': profit_loss_percent
            })
            
            total_value += current_value
            total_cost += cost_basis
        
        return {
            'total_value': total_value,
            'total_cost': total_cost,
            'total_profit_loss': total_value - total_cost,
            'total_profit_loss_percent': ((total_value / total_cost) - 1) * 100 if total_cost > 0 else 0,
            'positions': positions,
            'position_count': len(positions),
            'timestamp': datetime.now().isoformat()
        }
    
    def get_allocation(self) -> Dict[str, float]:
        """Berechnet die Asset-Allocation"""
        portfolio = self.get_portfolio_value()
        total = portfolio['total_value']
        
        if total == 0:
            return {}
        
        allocation = {}
        for pos in portfolio['positions']:
            allocation[pos['symbol']] = (pos['current_value'] / total) * 100
        
        return allocation
    
    def get_performance(self, days: int = 30) -> Dict[str, Any]:
        """Berechnet die Performance über einen Zeitraum"""
        cutoff_date = datetime.now() - timedelta(days=days)
        
        # Transaktionen im Zeitraum
        recent_transactions = [t for t in self.transactions if t.date >= cutoff_date]
        
        total_invested = sum(t.total for t in recent_transactions if t.transaction_type == 'buy')
        total_withdrawn = sum(t.total for t in recent_transactions if t.transaction_type == 'sell')
        total_dividends = sum(t.total for t in recent_transactions if t.transaction_type == 'dividend')
        
        return {
            'period_days': days,
            'transactions_count': len(recent_transactions),
            'total_invested': total_invested,
            'total_withdrawn': total_withdrawn,
            'total_dividends': total_dividends,
            'net_flow': total_invested - total_withdrawn + total_dividends
        }
    
    def get_transactions_history(self, limit: int = 20) -> List[Transaction]:
        """Holt die letzten Transaktionen"""
        sorted_transactions = sorted(self.transactions, key=lambda t: t.date, reverse=True)
        return sorted_transactions[:limit]


# =============================================================================
# BUDGET MANAGER
# =============================================================================

class BudgetManager:
    """Verwaltet Budgets"""
    
    def __init__(self, storage_path: str = None):
        self.storage_path = Path(storage_path or os.path.expanduser("~/.ultron/budgets.json"))
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        
        self.budgets: Dict[str, Budget] = {}
        self._load()
    
    def _load(self):
        if self.storage_path.exists():
            try:
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.budgets = {k: Budget.from_dict(v) for k, v in data.items()}
            except:
                pass
    
    def _save(self):
        try:
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump({k: v.to_dict() for k, v in self.budgets.items()}, f, indent=2)
        except Exception as e:
            print(f"Fehler beim Speichern: {e}")
    
    def create_budget(
        self,
        name: str,
        limit: float,
        period: str = "monthly",
        category: str = "Allgemein"
    ) -> Budget:
        """Erstellt ein neues Budget"""
        budget = Budget(name=name, limit=limit, period=period, category=category)
        self.budgets[name] = budget
        self._save()
        return budget
    
    def add_expense(self, budget_name: str, amount: float) -> bool:
        """Fügt eine Ausgabe hinzu"""
        if budget_name in self.budgets:
            self.budgets[budget_name].spent += amount
            self._save()
            return True
        return False
    
    def get_budget(self, name: str) -> Optional[Budget]:
        return self.budgets.get(name)
    
    def get_all_budgets(self) -> List[Budget]:
        return list(self.budgets.values())
    
    def get_budget_summary(self) -> Dict[str, Any]:
        """Holt eine Budget-Übersicht"""
        total_limit = sum(b.limit for b in self.budgets.values())
        total_spent = sum(b.spent for b in self.budgets.values())
        
        warnings = []
        for budget in self.budgets.values():
            if budget.percentage_used >= 90:
                warnings.append(f"{budget.name}: {budget.percentage_used:.1f}% verwendet!")
        
        return {
            'total_limit': total_limit,
            'total_spent': total_spent,
            'total_remaining': total_limit - total_spent,
            'budget_count': len(self.budgets),
            'warnings': warnings
        }
    
    def reset_monthly_budgets(self):
        """Setzt monatliche Budgets zurück"""
        for budget in self.budgets.values():
            if budget.period == "monthly":
                budget.spent = 0
                budget.start_date = datetime.now()
        self._save()


# =============================================================================
# FINANCE MANAGER (Combined)
# =============================================================================

class FinanceManager:
    """Kombiniert Portfolio und Budget Management"""
    
    def __init__(self):
        self.portfolio = PortfolioManager()
        self.budgets = BudgetManager()
        self.market_api = MarketDataAPI()
    
    # --- Quick Access Methods ---
    
    def get_stock_price(self, symbol: str) -> Optional[StockQuote]:
        """Holt schnell einen Aktienkurs"""
        return self.market_api.get_stock_quote(symbol)
    
    def get_crypto_price(self, symbol: str) -> Optional[Dict]:
        """Holt schnell einen Kryptokurs"""
        return self.market_api.get_crypto_quote(symbol)
    
    def get_market_overview(self) -> Dict[str, Any]:
        """Holt Marktübersicht"""
        return self.market_api.get_market_summary()
    
    def get_financial_summary(self) -> Dict[str, Any]:
        """Holt eine komplette Finanzübersicht"""
        portfolio = self.portfolio.get_portfolio_value()
        budgets = self.budgets.get_budget_summary()
        
        return {
            'portfolio': {
                'total_value': portfolio['total_value'],
                'profit_loss': portfolio['total_profit_loss'],
                'profit_loss_percent': portfolio['total_profit_loss_percent'],
                'position_count': portfolio['position_count']
            },
            'budgets': budgets,
            'timestamp': datetime.now().isoformat()
        }
    
    def format_portfolio_report(self) -> str:
        """Formatiert einen Portfolio-Bericht als Text"""
        portfolio = self.portfolio.get_portfolio_value()
        
        lines = ["📊 Portfolio Übersicht", "=" * 40]
        
        for pos in portfolio['positions']:
            emoji = "📈" if pos['profit_loss'] >= 0 else "📉"
            lines.append(
                f"{emoji} {pos['symbol']}: {pos['quantity']:.2f} Stück\n"
                f"   Wert: €{pos['current_value']:.2f} "
                f"({pos['profit_loss_percent']:+.1f}%)"
            )
        
        lines.append("=" * 40)
        lines.append(f"Gesamtwert: €{portfolio['total_value']:.2f}")
        lines.append(f"Gewinn/Verlust: €{portfolio['total_profit_loss']:.2f} ({portfolio['total_profit_loss_percent']:+.1f}%)")
        
        return "\n".join(lines)


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

_finance_manager = None

def get_finance_manager() -> FinanceManager:
    """Gibt die globale Finance Manager Instanz zurück"""
    global _finance_manager
    if _finance_manager is None:
        _finance_manager = FinanceManager()
    return _finance_manager

def get_stock(symbol: str) -> Optional[StockQuote]:
    """Holt Aktienkurs"""
    return get_finance_manager().get_stock_price(symbol)

def get_crypto(symbol: str) -> Optional[Dict]:
    """Holt Kryptokurs"""
    return get_finance_manager().get_crypto_price(symbol)

def get_portfolio() -> Dict[str, Any]:
    """Holt Portfolio-Übersicht"""
    return get_finance_manager().portfolio.get_portfolio_value()

def buy_stock(symbol: str, quantity: float, price: float) -> Transaction:
    """Kauft eine Aktie"""
    return get_finance_manager().portfolio.buy(symbol, quantity, price)


# =============================================================================
# TEST
# =============================================================================

if __name__ == "__main__":
    manager = get_finance_manager()
    
    print("=== Markt Test ===")
    
    # Aktie
    quote = manager.get_stock_price("AAPL")
    if quote:
        print(f"Apple: ${quote.price:.2f} ({quote.change_percent:+.2f}%)")
    
    # Krypto
    btc = manager.get_crypto_price("BTC")
    if btc:
        print(f"Bitcoin: €{btc['price_eur']:.2f} ({btc['change_24h']:+.2f}%)")
    
    # Portfolio Test
    print("\n=== Portfolio Test ===")
    manager.portfolio.buy("AAPL", 10, 150.0, name="Apple Inc.", fees=5.0)
    manager.portfolio.buy("BTC", 0.5, 40000.0, name="Bitcoin", asset_type="crypto")
    
    print(manager.format_portfolio_report())
