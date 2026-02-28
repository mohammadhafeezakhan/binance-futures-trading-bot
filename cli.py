import argparse
import logging
from client import BinanceFuturesClient


def validate_inputs(args):
    if args.side.upper() not in ["BUY", "SELL"]:
        raise ValueError("Side must be BUY or SELL")

    if args.type.upper() not in ["MARKET", "LIMIT"]:
        raise ValueError("Order type must be MARKET or LIMIT")

    if args.type.upper() == "LIMIT" and not args.price:
        raise ValueError("Price is required for LIMIT orders")

    if args.quantity <= 0:
        raise ValueError("Quantity must be greater than 0")


def main():
    parser = argparse.ArgumentParser(
        description="Binance Futures Demo Order CLI"
    )

    parser.add_argument("--symbol", required=True,
                        help="Trading pair (e.g., BTCUSDT)")
    parser.add_argument("--side", required=True,
                        help="BUY or SELL")
    parser.add_argument("--type", required=True,
                        help="MARKET or LIMIT")
    parser.add_argument("--quantity", type=float, required=True,
                        help="Order quantity")
    parser.add_argument("--price", type=float,
                        help="Price (required for LIMIT)")

    args = parser.parse_args()

    try:
        validate_inputs(args)

        client = BinanceFuturesClient()

        print("\n========== ORDER REQUEST ==========")
        print(f"Symbol   : {args.symbol}")
        print(f"Side     : {args.side}")
        print(f"Type     : {args.type}")
        print(f"Quantity : {args.quantity}")
        if args.price:
            print(f"Price    : {args.price}")

        response = client.place_order(
            symbol=args.symbol,
            side=args.side,
            order_type=args.type,
            quantity=args.quantity,
            price=args.price
        )

        print("\n========== ORDER RESPONSE ==========")
        print(f"Order ID     : {response.get('orderId')}")
        print(f"Status       : {response.get('status')}")
        print(f"Executed Qty : {response.get('executedQty')}")
        print(f"Avg Price    : {response.get('avgPrice', 'N/A')}")

        print("\n✅ Order placed successfully!")

    except Exception as e:
        logging.error(f"Order failed: {e}")
        print("\n❌ Order failed. Check logs for details.")


if __name__ == "__main__":
    main()