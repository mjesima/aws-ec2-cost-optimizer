import json

# Read AWS Pricing API response
with open("pricing_data.json", "r") as file:
    data = json.load(file)

print("\n===== AWS OFFICIAL PRICING =====\n")

found = False

for product_string in data["PriceList"]:

    product_data = json.loads(product_string)

    terms = product_data.get("terms", {})
    on_demand = terms.get("OnDemand", {})

    for term in on_demand.values():

        for dimension in term.get(
            "priceDimensions", {}
        ).values():

            price = dimension["pricePerUnit"].get("USD")

            if price is not None:
                print("Instance: t3.micro")
                print("Region: Mumbai")
                print("Operating System: Linux")
                print("Unit:", dimension.get("unit"))
                print("Hourly Price: $", price)

                hourly_price = float(price)
                monthly_price = hourly_price * 730

                print(
                    "Estimated Monthly Cost: $",
                    round(monthly_price, 2)
                )

                found = True

if not found:
    print("No On-Demand price found in the response.")

print("\n===== EXTRACTION COMPLETED =====")
