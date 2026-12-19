# Bakery orders

## Founder's words

I run a small bakery. Customers should order online for the next days: pick what they want, choose the delivery
day, and use a discount code when I hand one out. People keep asking what is in our bread, so I also want a page
that lists the allergens in each product. Web, laptop and phone. No accounts for customers.

## Users

- A customer orders bread and cakes for a later day and checks allergens before ordering.

## Journeys

1. **JRN-1 · Place an order.** Open the order form, set a quantity for one or more products, see the total, enter a
   name and a phone number, and place the order. (REQ-1)
2. **JRN-2 · Delivery date.** On the order form, choose the delivery day, from tomorrow up to 14 days ahead, and see
   it on the confirmation. (REQ-2)
3. **JRN-3 · Discount code.** On the order form, enter a discount code and see the total drop before placing the
   order. (REQ-3)
4. **JRN-4 · Allergens.** Open Allergens from the navigation and see each product with the allergens it contains.
   (REQ-4)

## Requirements

- **REQ-1 Order form.** AC1: a customer sets a quantity from 0 to 20 for each product and the total updates. AC2: a
  name (required, at most 80 characters) and a phone number (required, 7 to 20 digits, spaces or a leading +) are
  saved with the order. AC3: an order with no product shows "Add at least one product." and nothing is saved. AC4:
  after placing, a confirmation shows the order number, the products and the total.
- **REQ-2 Delivery date.** AC1: the order form has a delivery day, from tomorrow up to 14 days ahead, required. AC2:
  a day outside that range shows "Choose a day from tomorrow to 14 days ahead." and nothing is saved. AC3: the
  confirmation shows the chosen day.
- **REQ-3 Discount code.** AC1: the order form has an optional discount code. AC2: a code the owner keeps in the
  sample data takes its percentage off the total before the order is placed, and the order keeps the code and the
  discounted total. AC3: an unknown code shows "This code does not exist." and the total does not change.
- **REQ-4 Allergens page.** AC1: lists every product with its allergens, or "No listed allergens". AC2: reachable
  from the navigation on every page. AC3: loads in under 1 second.

## Out of scope

Payment, customer accounts, an owner's admin screen, editing or cancelling an order, and stock limits.
