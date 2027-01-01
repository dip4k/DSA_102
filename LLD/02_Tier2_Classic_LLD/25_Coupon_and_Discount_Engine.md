# LLD Problem #25: E-Commerce Coupon & Discount Rule Engine

**Tier:** 🟡 Tier 2 (Classic LLD — State & Strategy Mastery)  
**Problem Family:** 🟢 Family 2 — Strategy & Extensible Rules / 🟡 Family 3 — Stateful Workflow Engine  
**Primary Patterns:** Strategy Pattern, Composite Pattern (Rule Trees), Chain of Responsibility / Pipeline, Specification Pattern  
**Difficulty:** Hard (Flagship Machine Coding Round: 90 - 120 Mins)  
**Asked At:** Amazon, Flipkart, Swiggy, Razorpay, Zepto, Uber  

---

## 📌 Problem Context & Motivation

When a shopper checks out on platforms like Amazon, Flipkart, Swiggy, or Zepto, calculating the final price is one of the highest-stakes steps in the entire system. A single bug in the discount engine can wipe out profit margins in seconds or cause checkout failures during peak sales.

Think of a physical grocery receipt moving down a row of sequential coupon lanes at a supermarket register. Each lane checks whether the receipt qualifies, stamps a discount onto the running total, and passes the updated balance to the next lane—never allowing the final bill to drop below zero.

### Core Rules the Engine Must Support

- **Combining different promo types:** The engine supports percentage discounts with a ceiling cap (such as 50% off up to ₹150), flat discounts (such as ₹100 off carts worth ₹500 or more), and Buy X Get Y Free bundles (such as buying 2 Clothing items and getting the cheapest 1 free). It can also handle tiered slabs where larger carts unlock higher percentage savings.
- **Eligibility pipeline (reusable AND/OR rule checks):** Every promotion checks conditions such as minimum cart value, category item counts, first-order status, or VIP membership before applying. By composing simple rule objects with `AND`, `OR`, and `NOT`, product teams can build new campaign conditions without rewriting pricing code.
- **Stackability and deterministic order:** Stacking order matters because discounts are non-commutative—applying 10% off followed by ₹100 off gives a different total than applying ₹100 off followed by 10% off. To keep totals predictable and fair, the pipeline evaluates item-level promos first, then cart-level auto promos, then coupon codes, and finally payment-method cashback, while rejecting exclusive coupons when promotions are already applied.
- **Zero-loss invariant and flash-sale safety:** Combined discounts must never push the net total below zero, so every stage clamps its discount to the remaining payable balance. Under heavy traffic, the engine must also protect limited voucher quotas atomically so that 10,000 concurrent shoppers cannot oversell a 100-use flash coupon.

---

## 🎯 CrackingWalnuts 6-Step Methodology Applied

Before writing code, trace the design through six structured steps from business requirements to production defenses. Each stage narrows down one layer of the problem so that pricing math, eligibility logic, and concurrency stay cleanly separated.

```mermaid
%%{init: {"flowchart": {"htmlLabels": true, "padding": 20}, "themeCSS": "foreignObject { overflow: visible !important; }"}}%%
flowchart TD
    A["1. Requirements<br/>Caps, BxGy & Stacking"] --> B["2. Domain Classes<br/>Cart, Rule & Coupon"]
    B --> C["3. Relationships<br/>Composite Rules & Pipeline"]
    C --> D["4. Design Patterns<br/>Strategy & Specification"]
    D --> E["5. Safety Guards<br/>Clamp, Order & Quota Lock"]
    E --> F["6. Scale Defense<br/>Redis Atomic & Rule Tree"]

    style A fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style B fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style C fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style D fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style E fill:#ffebee,stroke:#c62828,color:#b71c1c
    style F fill:#e0f7fa,stroke:#00838f,color:#006064
```

- **Step 5 safety guard (order matters):** Applying 10% off then ₹100 off produces a different total than ₹100 off then 10% off, so the pipeline enforces a fixed stage order rather than letting promos run arbitrarily.
- **Step 6 scale defense (reusable rule tree):** Instead of slow external rule engines, production services compile eligibility checks into a reusable in-memory tree of `AND` / `OR` conditions that runs in microseconds.

---

## 🏛️ Architecture & Core Design Patterns

Separating *whether* a discount qualifies (`IRuleSpecification`) from *how much* it subtracts (`IDiscountStrategy`) keeps every new campaign small and independently testable. The `DiscountPipeline` coordinates both pieces in a fixed order so that coupons and automatic promotions never step on each other.

```mermaid
classDiagram
    direction TB

    class DiscountPipeline {
        -List~IDiscountStage~ _stages
        +Execute(Cart cart, EvaluationContext context) DiscountSummary
    }

    class IDiscountStrategy {
        <<interface>>
        +CalculateDiscount(Cart cart, DiscountContext context) decimal
    }

    class PercentageDiscountStrategy {
        +decimal Percentage
        +decimal? MaxCap
        +CalculateDiscount()
    }

    class FlatDiscountStrategy {
        +decimal FlatAmount
        +CalculateDiscount()
    }

    class BuyXGetYFreeStrategy {
        +int BuyCount
        +int FreeCount
        +ProductCategory TargetCategory
        +CalculateDiscount()
    }

    class IRuleSpecification {
        <<interface>>
        +IsSatisfiedBy(Cart cart, EvaluationContext context) bool
    }

    class AndSpecification {
        -IRuleSpecification _left
        -IRuleSpecification _right
        +IsSatisfiedBy()
    }

    class MinCartValueSpecification {
        +decimal MinValue
        +IsSatisfiedBy()
    }

    class DiscountRule {
        +string RuleId
        +string Name
        +int Priority
        +bool IsStackable
        +IRuleSpecification Eligibility
        +IDiscountStrategy CalculationStrategy
        +Apply(Cart cart, EvaluationContext context) decimal
    }

    class Coupon {
        +string Code
        +DiscountRule Rule
        +int GlobalUsageLimit
        +int CurrentUsageCount
        +bool TryRedeem()
    }

    class Cart {
        +string UserId
        +List~CartItem~ Items
        +decimal Subtotal
        +decimal TotalDiscount
        +decimal NetTotal
        +ApplyDiscount(decimal amount)
    }

    DiscountPipeline --> DiscountRule : evaluates
    DiscountRule --> IRuleSpecification : checks
    DiscountRule --> IDiscountStrategy : calculates
    IRuleSpecification <|.. AndSpecification : composite
    IRuleSpecification <|.. MinCartValueSpecification : implements
    IDiscountStrategy <|.. PercentageDiscountStrategy : implements
    IDiscountStrategy <|.. FlatDiscountStrategy : implements
    IDiscountStrategy <|.. BuyXGetYFreeStrategy : implements
    Coupon --> DiscountRule : wraps
```

---

## 💻 Production-Ready C# Implementation (.NET 8 / C# 12)

This C# implementation models the full coupon lane pipeline with immutable records, composable `AND`/`OR` eligibility checks, negative-subtotal clamping, and lock-free atomic quota redemption. Read through the comments in `Coupon.TryRedeem()` and `CouponCodeStage.Process()` to see how race conditions and exclusivity rules are enforced safely.

```csharp
using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Linq;
using System.Threading;

namespace CouponEngine.Design;

// ============================================================================
// 1. DOMAIN MODELS & VALUE OBJECTS
// ============================================================================

public enum ProductCategory
{
    Electronics,
    Clothing,
    Groceries,
    Books,
    Beauty
}

public sealed record Product(string Id, string Name, ProductCategory Category, decimal Price);

public sealed class CartItem
{
    public Product Product { get; }
    public int Quantity { get; }
    public decimal UnitPrice => Product.Price;
    public decimal TotalPrice => UnitPrice * Quantity;
    public decimal DiscountApplied { get; private set; }
    public decimal FinalPrice => Math.Max(0, TotalPrice - DiscountApplied);

    public CartItem(Product product, int quantity)
    {
        if (quantity <= 0) throw new ArgumentException("Quantity must be positive.");
        Product = product ?? throw new ArgumentNullException(nameof(product));
        Quantity = quantity;
    }

    public void AllocateDiscount(decimal amount)
    {
        DiscountApplied += amount;
    }
}

public sealed class Cart
{
    public string CartId { get; }
    public string UserId { get; }
    public bool IsUserFirstOrder { get; }
    public bool IsUserPrimeMember { get; }
    private readonly List<CartItem> _items = new();
    private readonly List<AppliedDiscount> _appliedDiscounts = new();

    public IReadOnlyList<CartItem> Items => _items.AsReadOnly();
    public IReadOnlyList<AppliedDiscount> AppliedDiscounts => _appliedDiscounts.AsReadOnly();

    public decimal Subtotal => _items.Sum(i => i.TotalPrice);
    public decimal TotalDiscount => _appliedDiscounts.Sum(d => d.Amount);
    public decimal NetTotal => Math.Max(0, Subtotal - TotalDiscount);

    public Cart(string cartId, string userId, bool isFirstOrder = false, bool isPrime = false)
    {
        CartId = cartId;
        UserId = userId;
        IsUserFirstOrder = isFirstOrder;
        IsUserPrimeMember = isPrime;
    }

    public void AddItem(Product product, int quantity)
    {
        _items.Add(new CartItem(product, quantity));
    }

    public void AddAppliedDiscount(AppliedDiscount discount)
    {
        _appliedDiscounts.Add(discount);
    }
}

public sealed record AppliedDiscount(
    string RuleId,
    string Description,
    decimal Amount,
    bool IsCoupon
);

public sealed record EvaluationContext(
    DateTime Timestamp,
    string? CouponCode = null
);

// ============================================================================
// 2. SPECIFICATION PATTERN (Composite Rule Eligibility)
// ============================================================================

public interface IRuleSpecification
{
    bool IsSatisfiedBy(Cart cart, EvaluationContext context);
}

public sealed class MinCartValueSpecification : IRuleSpecification
{
    public decimal MinValue { get; }

    public MinCartValueSpecification(decimal minValue)
    {
        MinValue = minValue;
    }

    public bool IsSatisfiedBy(Cart cart, EvaluationContext context) => cart.Subtotal >= MinValue;
}

public sealed class CategoryItemCountSpecification : IRuleSpecification
{
    public ProductCategory Category { get; }
    public int MinRequiredItems { get; }

    public CategoryItemCountSpecification(ProductCategory category, int minRequiredItems)
    {
        Category = category;
        MinRequiredItems = minRequiredItems;
    }

    public bool IsSatisfiedBy(Cart cart, EvaluationContext context) =>
        cart.Items.Where(i => i.Product.Category == Category).Sum(i => i.Quantity) >= MinRequiredItems;
}

public sealed class FirstOrderOnlySpecification : IRuleSpecification
{
    public bool IsSatisfiedBy(Cart cart, EvaluationContext context) => cart.IsUserFirstOrder;
}

public sealed class PrimeMemberOnlySpecification : IRuleSpecification
{
    public bool IsSatisfiedBy(Cart cart, EvaluationContext context) => cart.IsUserPrimeMember;
}

// Composite Specifications: AND, OR, NOT
public sealed class AndSpecification : IRuleSpecification
{
    private readonly IRuleSpecification _left;
    private readonly IRuleSpecification _right;

    public AndSpecification(IRuleSpecification left, IRuleSpecification right)
    {
        _left = left;
        _right = right;
    }

    public bool IsSatisfiedBy(Cart cart, EvaluationContext context) =>
        _left.IsSatisfiedBy(cart, context) && _right.IsSatisfiedBy(cart, context);
}

public sealed class OrSpecification : IRuleSpecification
{
    private readonly IRuleSpecification _left;
    private readonly IRuleSpecification _right;

    public OrSpecification(IRuleSpecification left, IRuleSpecification right)
    {
        _left = left;
        _right = right;
    }

    public bool IsSatisfiedBy(Cart cart, EvaluationContext context) =>
        _left.IsSatisfiedBy(cart, context) || _right.IsSatisfiedBy(cart, context);
}

// ============================================================================
// 3. DISCOUNT CALCULATION STRATEGY (Strategy Pattern)
// ============================================================================

public interface IDiscountStrategy
{
    string StrategyName { get; }
    decimal CalculateDiscount(Cart cart, EvaluationContext context);
}

/// <summary>
/// Percentage discount with optional ceiling cap (e.g. 20% off up to ₹150)
/// </summary>
public sealed class PercentageDiscountStrategy : IDiscountStrategy
{
    public decimal Percentage { get; }
    public decimal? MaxCap { get; }
    public string StrategyName => $"{Percentage}% Discount (Cap: {(MaxCap.HasValue ? $"₹{MaxCap}" : "None")})";

    public PercentageDiscountStrategy(decimal percentage, decimal? maxCap = null)
    {
        if (percentage <= 0 || percentage > 100)
            throw new ArgumentOutOfRangeException(nameof(percentage), "Percentage must be between 1 and 100.");
        Percentage = percentage;
        MaxCap = maxCap;
    }

    public decimal CalculateDiscount(Cart cart, EvaluationContext context)
    {
        // Compute against remaining payable so earlier lanes reduce the percentage base
        decimal rawDiscount = (cart.Subtotal - cart.TotalDiscount) * (Percentage / 100.0m);
        if (MaxCap.HasValue)
        {
            rawDiscount = Math.Min(rawDiscount, MaxCap.Value);
        }
        return Math.Round(rawDiscount, 2);
    }
}

/// <summary>
/// Flat fixed amount discount (e.g. ₹100 off)
/// </summary>
public sealed class FlatDiscountStrategy : IDiscountStrategy
{
    public decimal Amount { get; }
    public string StrategyName => $"Flat ₹{Amount} Off";

    public FlatDiscountStrategy(decimal amount)
    {
        if (amount <= 0) throw new ArgumentOutOfRangeException(nameof(amount), "Amount must be positive.");
        Amount = amount;
    }

    public decimal CalculateDiscount(Cart cart, EvaluationContext context)
    {
        // Zero-loss invariant: never discount more than what the customer still owes
        decimal remainingPayable = cart.Subtotal - cart.TotalDiscount;
        return Math.Min(Amount, remainingPayable);
    }
}

/// <summary>
/// Buy X Get Y Free (BxGy) in a specific category: frees the cheapest Y items
/// </summary>
public sealed class BuyXGetYFreeStrategy : IDiscountStrategy
{
    public int BuyCount { get; }
    public int FreeCount { get; }
    public ProductCategory TargetCategory { get; }
    public string StrategyName => $"Buy {BuyCount} Get {FreeCount} Free on {TargetCategory}";

    public BuyXGetYFreeStrategy(int buyCount, int freeCount, ProductCategory targetCategory)
    {
        if (buyCount < 1 || freeCount < 1)
            throw new ArgumentException("Buy and Free counts must be at least 1.");
        BuyCount = buyCount;
        FreeCount = freeCount;
        TargetCategory = targetCategory;
    }

    public decimal CalculateDiscount(Cart cart, EvaluationContext context)
    {
        // Flatten matching items into individual units sorted ascending by price
        var categoryUnits = cart.Items
            .Where(i => i.Product.Category == TargetCategory)
            .SelectMany(i => Enumerable.Repeat(i.Product.Price, i.Quantity))
            .OrderBy(price => price)
            .ToList();

        int groupSize = BuyCount + FreeCount;
        int eligibleGroups = categoryUnits.Count / groupSize;

        if (eligibleGroups == 0) return 0.0m;

        // The cheapest 'eligibleGroups * FreeCount' items become free
        int itemsToDiscount = eligibleGroups * FreeCount;
        decimal totalFreeAmount = categoryUnits.Take(itemsToDiscount).Sum();

        return totalFreeAmount;
    }
}

// ============================================================================
// 4. DISCOUNT RULES & COUPON VALUE OBJECTS
// ============================================================================

public sealed class DiscountRule
{
    public string RuleId { get; }
    public string Name { get; }
    public int Priority { get; } // Lower number = higher priority
    public bool IsStackable { get; }
    public IRuleSpecification EligibilitySpec { get; }
    public IDiscountStrategy CalculationStrategy { get; }

    public DiscountRule(
        string ruleId,
        string name,
        int priority,
        bool isStackable,
        IRuleSpecification eligibilitySpec,
        IDiscountStrategy calculationStrategy)
    {
        RuleId = ruleId;
        Name = name;
        Priority = priority;
        IsStackable = isStackable;
        EligibilitySpec = eligibilitySpec;
        CalculationStrategy = calculationStrategy;
    }

    public bool IsEligible(Cart cart, EvaluationContext context) =>
        EligibilitySpec.IsSatisfiedBy(cart, context);

    public decimal Evaluate(Cart cart, EvaluationContext context) =>
        CalculationStrategy.CalculateDiscount(cart, context);
}

public sealed class Coupon
{
    public string Code { get; }
    public DiscountRule AssociatedRule { get; }
    public int MaxGlobalRedemptions { get; }
    public DateTime ExpiryDate { get; }

    private int _redemptionCounter;

    public int CurrentRedemptions => _redemptionCounter;
    public bool IsExpired(DateTime now) => now > ExpiryDate;

    public Coupon(string code, DiscountRule associatedRule, int maxGlobalRedemptions, DateTime expiryDate)
    {
        Code = code ?? throw new ArgumentNullException(nameof(code));
        AssociatedRule = associatedRule ?? throw new ArgumentNullException(nameof(associatedRule));
        MaxGlobalRedemptions = maxGlobalRedemptions;
        ExpiryDate = expiryDate;
    }

    /// <summary>
    /// Thread-safe atomic quota redemption using a lock-free Compare-And-Swap loop.
    /// Prevents concurrent threads from overselling limited flash-sale coupons.
    /// </summary>
    public bool TryRedeem()
    {
        while (true)
        {
            int current = _redemptionCounter;
            if (current >= MaxGlobalRedemptions)
            {
                return false; // Quota exhausted
            }

            // Atomically claim one slot only if no other thread modified _redemptionCounter first
            if (Interlocked.CompareExchange(ref _redemptionCounter, current + 1, current) == current)
            {
                return true; // Successfully claimed
            }
        }
    }
}

// ============================================================================
// 5. DISCOUNT EVALUATION PIPELINE (Pipeline / Chain of Responsibility)
// ============================================================================

public interface IDiscountStage
{
    void Process(Cart cart, EvaluationContext context);
}

/// <summary>
/// Stage 1: Evaluates automatic sitewide and category promotions
/// </summary>
public sealed class AutoPromotionStage : IDiscountStage
{
    private readonly List<DiscountRule> _autoRules;

    public AutoPromotionStage(IEnumerable<DiscountRule> autoRules)
    {
        _autoRules = autoRules.OrderBy(r => r.Priority).ToList();
    }

    public void Process(Cart cart, EvaluationContext context)
    {
        foreach (var rule in _autoRules)
        {
            if (rule.IsEligible(cart, context))
            {
                decimal discount = rule.Evaluate(cart, context);
                if (discount > 0)
                {
                    // Clamp to remaining payable
                    decimal applicable = Math.Min(discount, cart.Subtotal - cart.TotalDiscount);
                    if (applicable > 0)
                    {
                        cart.AddAppliedDiscount(new AppliedDiscount(rule.RuleId, rule.Name, applicable, IsCoupon: false));
                    }
                }
            }
        }
    }
}

/// <summary>
/// Stage 2: Evaluates explicit Coupon Code entered by customer
/// Enforces: Exclusivity/Stackability, Expiry, Quotas, and Eligibility
/// </summary>
public sealed class CouponCodeStage : IDiscountStage
{
    private readonly ConcurrentDictionary<string, Coupon> _couponRepository;

    public CouponCodeStage(IEnumerable<Coupon> coupons)
    {
        _couponRepository = new ConcurrentDictionary<string, Coupon>(
            coupons.ToDictionary(c => c.Code, StringComparer.OrdinalIgnoreCase));
    }

    public void Process(Cart cart, EvaluationContext context)
    {
        if (string.IsNullOrWhiteSpace(context.CouponCode)) return;

        if (!_couponRepository.TryGetValue(context.CouponCode, out var coupon))
        {
            Console.WriteLine($"⚠️ Coupon '{context.CouponCode}' does not exist.");
            return;
        }

        if (coupon.IsExpired(context.Timestamp))
        {
            Console.WriteLine($"⚠️ Coupon '{coupon.Code}' has expired on {coupon.ExpiryDate:yyyy-MM-dd}.");
            return;
        }

        // Mutual exclusivity check: If cart already has promotions and coupon is non-stackable
        if (!coupon.AssociatedRule.IsStackable && cart.AppliedDiscounts.Count > 0)
        {
            Console.WriteLine($"⚠️ Coupon '{coupon.Code}' cannot be stacked with existing cart promotions.");
            return;
        }

        // Check rule eligibility
        if (!coupon.AssociatedRule.IsEligible(cart, context))
        {
            Console.WriteLine($"⚠️ Cart does not meet eligibility requirements for coupon '{coupon.Code}'.");
            return;
        }

        // Thread-safe quota redemption
        if (!coupon.TryRedeem())
        {
            Console.WriteLine($"⚠️ Coupon '{coupon.Code}' has reached its global redemption quota!");
            return;
        }

        decimal discount = coupon.AssociatedRule.Evaluate(cart, context);
        decimal maxApplicable = Math.Min(discount, cart.Subtotal - cart.TotalDiscount);

        if (maxApplicable > 0)
        {
            cart.AddAppliedDiscount(new AppliedDiscount(
                coupon.AssociatedRule.RuleId,
                $"{coupon.Code} - {coupon.AssociatedRule.Name}",
                maxApplicable,
                IsCoupon: true));
        }
    }
}

public sealed class DiscountEngine
{
    private readonly List<IDiscountStage> _stages = new();

    public void AddStage(IDiscountStage stage)
    {
        _stages.Add(stage);
    }

    public void EvaluateCart(Cart cart, EvaluationContext context)
    {
        foreach (var stage in _stages)
        {
            stage.Process(cart, context);
        }
    }
}

// ============================================================================
// 6. VERIFICATION DRIVER & REAL-WORLD SCENARIOS (Program.cs)
// ============================================================================

public static class Program
{
    public static void Main()
    {
        Console.WriteLine("==========================================================");
        Console.WriteLine("🏷️ E-COMMERCE COUPON & DISCOUNT RULE ENGINE (.NET 8)");
        Console.WriteLine("==========================================================\n");

        // Catalog setup
        var pMacbook = new Product("SKU-1", "MacBook Pro M3", ProductCategory.Electronics, 150000m);
        var pAirPods = new Product("SKU-2", "AirPods Pro", ProductCategory.Electronics, 20000m);
        var pTShirt1 = new Product("SKU-3", "Polo T-Shirt Blue", ProductCategory.Clothing, 1200m);
        var pTShirt2 = new Product("SKU-4", "Linen Shirt White", ProductCategory.Clothing, 1800m);
        var pJeans = new Product("SKU-5", "Denim Slim Jeans", ProductCategory.Clothing, 2500m);
        var pCoffee = new Product("SKU-6", "Arabica Coffee Beans", ProductCategory.Groceries, 600m);

        // Rule 1: Buy 2 Get 1 Free on Clothing (BxGy Strategy)
        var bxgyRule = new DiscountRule(
            "RULE_BXGY_CLOTHING",
            "Buy 2 Get 1 Free on Clothing",
            priority: 1,
            isStackable: true,
            eligibilitySpec: new CategoryItemCountSpecification(ProductCategory.Clothing, minRequiredItems: 3),
            calculationStrategy: new BuyXGetYFreeStrategy(buyCount: 2, freeCount: 1, ProductCategory.Clothing)
        );

        // Rule 2: Automatic Flat ₹500 off on Cart Subtotal >= ₹50,000
        var autoHighValueRule = new DiscountRule(
            "RULE_AUTO_HIGH_VAL",
            "Flat ₹500 Mega Cart Bonus",
            priority: 2,
            isStackable: true,
            eligibilitySpec: new MinCartValueSpecification(50000m),
            calculationStrategy: new FlatDiscountStrategy(500m)
        );

        // Coupons:
        // Coupon A: "WELCOME50" - 50% off up to ₹150 for first time users
        var welcomeRule = new DiscountRule(
            "RULE_WELCOME50",
            "50% off up to ₹150 for New Users",
            priority: 3,
            isStackable: true,
            eligibilitySpec: new AndSpecification(new FirstOrderOnlySpecification(), new MinCartValueSpecification(300m)),
            calculationStrategy: new PercentageDiscountStrategy(50m, maxCap: 150m)
        );
        var couponWelcome = new Coupon("WELCOME50", welcomeRule, maxGlobalRedemptions: 100, DateTime.UtcNow.AddDays(30));

        // Coupon B: "BIGSALE20" - 20% off up to ₹5,000 (Non-stackable exclusive coupon!)
        var exclusiveRule = new DiscountRule(
            "RULE_BIGSALE20",
            "20% off Super Sale (Non-stackable)",
            priority: 3,
            isStackable: false, // Mutually exclusive
            eligibilitySpec: new MinCartValueSpecification(1000m),
            calculationStrategy: new PercentageDiscountStrategy(20m, maxCap: 5000m)
        );
        var couponBigSale = new Coupon("BIGSALE20", exclusiveRule, maxGlobalRedemptions: 2, DateTime.UtcNow.AddDays(5));

        // Initialize Engine & Pipeline
        var engine = new DiscountEngine();
        engine.AddStage(new AutoPromotionStage(new[] { bxgyRule, autoHighValueRule }));
        engine.AddStage(new CouponCodeStage(new[] { couponWelcome, couponBigSale }));

        // --------------------------------------------------------------------
        // Scenario 1: Buy 2 Get 1 Free on Clothing + First Order Coupon WELCOME50
        // --------------------------------------------------------------------
        Console.WriteLine("--- 🛍️ Scenario 1: Buy 2 Get 1 Free on Clothing + Coupon 'WELCOME50' ---");
        var cart1 = new Cart("CART-001", "User-Alice", isFirstOrder: true);
        cart1.AddItem(pTShirt1, 1); // ₹1,200 (cheapest -> free!)
        cart1.AddItem(pTShirt2, 1); // ₹1,800
        cart1.AddItem(pJeans, 1);   // ₹2,500
        cart1.AddItem(pCoffee, 1);  // ₹600

        var context1 = new EvaluationContext(DateTime.UtcNow, CouponCode: "WELCOME50");
        engine.EvaluateCart(cart1, context1);
        PrintCartReceipt(cart1);

        // --------------------------------------------------------------------
        // Scenario 2: Non-Stackable Exclusive Coupon Attempt
        // --------------------------------------------------------------------
        Console.WriteLine("--- 🛍️ Scenario 2: Trying Non-Stackable 'BIGSALE20' with existing promo ---");
        var cart2 = new Cart("CART-002", "User-Bob", isFirstOrder: false);
        cart2.AddItem(pTShirt1, 1);
        cart2.AddItem(pTShirt2, 1);
        cart2.AddItem(pJeans, 1); // triggers BxGy auto promotion

        var context2 = new EvaluationContext(DateTime.UtcNow, CouponCode: "BIGSALE20");
        engine.EvaluateCart(cart2, context2);
        PrintCartReceipt(cart2);

        // --------------------------------------------------------------------
        // Scenario 3: High-Value Cart (Electronics + Auto Flat ₹500)
        // --------------------------------------------------------------------
        Console.WriteLine("--- 🛍️ Scenario 3: High-Value Electronics (Flat ₹500 Auto Discount) ---");
        var cart3 = new Cart("CART-003", "User-Charlie", isFirstOrder: false);
        cart3.AddItem(pMacbook, 1); // ₹150,000

        var context3 = new EvaluationContext(DateTime.UtcNow);
        engine.EvaluateCart(cart3, context3);
        PrintCartReceipt(cart3);

        // --------------------------------------------------------------------
        // Scenario 4: Concurrency Stress Test on Coupon Redemptions
        // --------------------------------------------------------------------
        Console.WriteLine("--- ⚡ Scenario 4: Concurrency Stress Test on Coupon Quota (Quota = 2) ---");
        int successCount = 0;
        int rejectCount = 0;

        Parallel.For(0, 10, i =>
        {
            if (couponBigSale.TryRedeem())
            {
                Interlocked.Increment(ref successCount);
            }
            else
            {
                Interlocked.Increment(ref rejectCount);
            }
        });

        Console.WriteLine($"Concurrency Race Results: {successCount} Redeemed, {rejectCount} Rejected. (Max Quota: {couponBigSale.MaxGlobalRedemptions})");
    }

    private static void PrintCartReceipt(Cart cart)
    {
        Console.WriteLine($"Subtotal:       ₹{cart.Subtotal:N2}");
        foreach (var d in cart.AppliedDiscounts)
        {
            Console.WriteLine($"  - [{(d.IsCoupon ? "COUPON" : "AUTO")}] {d.Description}: -₹{d.Amount:N2}");
        }
        Console.WriteLine($"Total Discount: ₹{cart.TotalDiscount:N2}");
        Console.WriteLine($"Net Payable:    ₹{cart.NetTotal:N2}\n");
    }
}
```

---

## 🐍 Production-Ready Python (3.11+) Secondary Implementation

This Python counterpart mirrors the C# pipeline using `Decimal` for exact currency math, composable `AND`/`OR` rule checks, negative-subtotal clamping, and a thread-safe `Coupon` wrapper guarded by `threading.Lock`. Run the file directly to verify single-cart scenarios and a multi-threaded flash-sale quota test.

```python
from __future__ import annotations
from abc import ABC, abstractmethod
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP
from enum import Enum
import threading
from typing import Dict, List, Optional


class ProductCategory(Enum):
    ELECTRONICS = "ELECTRONICS"
    CLOTHING = "CLOTHING"
    GROCERY = "GROCERY"
    BOOKS = "BOOKS"


@dataclass(frozen=True)
class CartItem:
    sku: str
    name: str
    category: ProductCategory
    unit_price: Decimal
    quantity: int

    @property
    def total_price(self) -> Decimal:
        return self.unit_price * Decimal(self.quantity)


@dataclass(frozen=True)
class DiscountRecord:
    description: str
    amount: Decimal
    is_coupon: bool = False


class Cart:
    def __init__(self, user_id: str, is_first_order: bool = False, is_vip: bool = False):
        self.user_id = user_id
        self.is_first_order = is_first_order
        self.is_vip = is_vip
        self._items: List[CartItem] = []
        self._applied_discounts: List[DiscountRecord] = []

    def add_item(self, item: CartItem) -> None:
        self._items.append(item)

    @property
    def items(self) -> List[CartItem]:
        return list(self._items)

    @property
    def subtotal(self) -> Decimal:
        return sum((i.total_price for i in self._items), Decimal("0.00"))

    @property
    def total_discount(self) -> Decimal:
        return sum((d.amount for d in self._applied_discounts), Decimal("0.00"))

    @property
    def net_total(self) -> Decimal:
        # Zero-loss clamp guarantees the payable bill never goes negative
        return max(Decimal("0.00"), self.subtotal - self.total_discount)

    def apply_discount(self, description: str, amount: Decimal, is_coupon: bool = False) -> None:
        # Clamp every lane's discount against the remaining payable balance
        effective = min(amount, self.net_total)
        if effective > Decimal("0.00"):
            self._applied_discounts.append(DiscountRecord(description, effective, is_coupon))

    @property
    def applied_discounts(self) -> List[DiscountRecord]:
        return list(self._applied_discounts)


# -------------------- Specification Pattern (Reusable AND/OR Rule Tree) --------------------
class Specification(ABC):
    @abstractmethod
    def is_satisfied_by(self, cart: Cart) -> bool:
        pass

    def __and__(self, other: Specification) -> Specification:
        return AndSpecification(self, other)

    def __or__(self, other: Specification) -> Specification:
        return OrSpecification(self, other)


class AndSpecification(Specification):
    def __init__(self, left: Specification, right: Specification):
        self.left = left
        self.right = right

    def is_satisfied_by(self, cart: Cart) -> bool:
        return self.left.is_satisfied_by(cart) and self.right.is_satisfied_by(cart)


class OrSpecification(Specification):
    def __init__(self, left: Specification, right: Specification):
        self.left = left
        self.right = right

    def is_satisfied_by(self, cart: Cart) -> bool:
        return self.left.is_satisfied_by(cart) or self.right.is_satisfied_by(cart)


class MinCartValueSpecification(Specification):
    def __init__(self, min_val: Decimal):
        self.min_val = min_val

    def is_satisfied_by(self, cart: Cart) -> bool:
        return cart.subtotal >= self.min_val


class FirstOrderSpecification(Specification):
    def is_satisfied_by(self, cart: Cart) -> bool:
        return cart.is_first_order


class CategoryItemCountSpecification(Specification):
    def __init__(self, category: ProductCategory, min_count: int):
        self.category = category
        self.min_count = min_count

    def is_satisfied_by(self, cart: Cart) -> bool:
        count = sum(i.quantity for i in cart.items if i.category == self.category)
        return count >= self.min_count


# -------------------- Strategy Pattern (Discount Calculations) --------------------
class PromoStrategy(ABC):
    @property
    @abstractmethod
    def code(self) -> str:
        pass

    @property
    @abstractmethod
    def is_coupon(self) -> bool:
        pass

    @property
    @abstractmethod
    def is_stackable(self) -> bool:
        pass

    @abstractmethod
    def is_eligible(self, cart: Cart) -> bool:
        pass

    @abstractmethod
    def evaluate(self, cart: Cart) -> None:
        pass


class PercentagePromo(PromoStrategy):
    def __init__(
        self,
        code: str,
        percentage: Decimal,
        max_cap: Decimal,
        predicate: Specification,
        is_coupon: bool = False,
        is_stackable: bool = True,
    ):
        if percentage <= Decimal("0") or percentage > Decimal("100"):
            raise ValueError("Percentage must be between 1 and 100.")
        self._code = code
        self.percentage = percentage
        self.max_cap = max_cap
        self.predicate = predicate
        self._is_coupon = is_coupon
        self._is_stackable = is_stackable

    @property
    def code(self) -> str:
        return self._code

    @property
    def is_coupon(self) -> bool:
        return self._is_coupon

    @property
    def is_stackable(self) -> bool:
        return self._is_stackable

    def is_eligible(self, cart: Cart) -> bool:
        return self.predicate.is_satisfied_by(cart)

    def evaluate(self, cart: Cart) -> None:
        if not self.is_eligible(cart):
            return
        # Apply percentage to remaining balance so earlier lanes reduce the discount base
        raw = (cart.net_total * (self.percentage / Decimal("100"))).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        discount = min(raw, self.max_cap)
        cart.apply_discount(
            f"{self._code} ({self.percentage}% off up to ₹{self.max_cap})",
            discount,
            self._is_coupon,
        )


class FlatDiscountPromo(PromoStrategy):
    def __init__(
        self,
        code: str,
        flat_amount: Decimal,
        predicate: Specification,
        is_coupon: bool = False,
        is_stackable: bool = True,
    ):
        if flat_amount <= Decimal("0"):
            raise ValueError("Flat amount must be positive.")
        self._code = code
        self.flat_amount = flat_amount
        self.predicate = predicate
        self._is_coupon = is_coupon
        self._is_stackable = is_stackable

    @property
    def code(self) -> str:
        return self._code

    @property
    def is_coupon(self) -> bool:
        return self._is_coupon

    @property
    def is_stackable(self) -> bool:
        return self._is_stackable

    def is_eligible(self, cart: Cart) -> bool:
        return self.predicate.is_satisfied_by(cart)

    def evaluate(self, cart: Cart) -> None:
        if not self.is_eligible(cart):
            return
        # Cart.apply_discount clamps flat_amount to net_total to prevent negative subtotals
        cart.apply_discount(
            f"{self._code} (Flat ₹{self.flat_amount} off)",
            self.flat_amount,
            self._is_coupon,
        )


class BuyXGetYFreePromo(PromoStrategy):
    def __init__(
        self,
        code: str,
        buy_count: int,
        free_count: int,
        category: ProductCategory,
        is_stackable: bool = True,
    ):
        if buy_count < 1 or free_count < 1:
            raise ValueError("Buy and free counts must be at least 1.")
        self._code = code
        self.buy_count = buy_count
        self.free_count = free_count
        self.category = category
        self._is_stackable = is_stackable
        self.predicate = CategoryItemCountSpecification(category, buy_count + free_count)

    @property
    def code(self) -> str:
        return self._code

    @property
    def is_coupon(self) -> bool:
        return False

    @property
    def is_stackable(self) -> bool:
        return self._is_stackable

    def is_eligible(self, cart: Cart) -> bool:
        return self.predicate.is_satisfied_by(cart)

    def evaluate(self, cart: Cart) -> None:
        if not self.is_eligible(cart):
            return
        # Expand quantities and sort ascending so the cheapest qualifying units become free
        unit_prices: List[Decimal] = []
        for item in cart.items:
            if item.category == self.category:
                unit_prices.extend([item.unit_price] * item.quantity)
        unit_prices.sort()

        group_size = self.buy_count + self.free_count
        free_items = (len(unit_prices) // group_size) * self.free_count
        if free_items > 0:
            discount = sum(unit_prices[:free_items], Decimal("0.00"))
            cart.apply_discount(
                f"{self._code} (Buy {self.buy_count} Get {self.free_count} Free)",
                discount,
                is_coupon=False,
            )


# -------------------- Thread-Safe Coupon Quota Wrapper --------------------
class Coupon:
    def __init__(
        self,
        code: str,
        promo: PromoStrategy,
        max_global_redemptions: int,
        expiry_date: datetime,
    ):
        self.code = code.upper()
        self.promo = promo
        self.max_global_redemptions = max_global_redemptions
        self.expiry_date = expiry_date
        self._redemption_count = 0
        # Mutex ensures check-and-increment runs atomically across worker threads
        self._lock = threading.Lock()

    @property
    def current_redemptions(self) -> int:
        with self._lock:
            return self._redemption_count

    def is_expired(self, now: datetime) -> bool:
        return now > self.expiry_date

    def try_redeem(self) -> bool:
        with self._lock:
            if self._redemption_count >= self.max_global_redemptions:
                return False  # Quota exhausted
            self._redemption_count += 1
            return True


# -------------------- Promotion Engine Pipeline --------------------
class PromotionEngine:
    def __init__(self) -> None:
        self.auto_promos: List[PromoStrategy] = []
        self.coupon_registry: Dict[str, Coupon] = {}

    def register_auto_promo(self, promo: PromoStrategy) -> None:
        self.auto_promos.append(promo)

    def register_coupon(self, coupon: Coupon) -> None:
        self.coupon_registry[coupon.code.upper()] = coupon

    def apply_promotions(
        self,
        cart: Cart,
        coupon_code: Optional[str] = None,
        now: Optional[datetime] = None,
    ) -> None:
        timestamp = now or datetime.now(timezone.utc)

        # Phase 1: Automatic promotions (deterministic registration order)
        for promo in self.auto_promos:
            promo.evaluate(cart)

        # Phase 2: Explicit coupon code with expiry, stackability, and atomic quota guards
        if not coupon_code:
            return

        coupon = self.coupon_registry.get(coupon_code.strip().upper())
        if not coupon:
            print(f"Coupon '{coupon_code}' does not exist.")
            return
        if coupon.is_expired(timestamp):
            print(f"Coupon '{coupon.code}' has expired.")
            return
        if not coupon.promo.is_stackable and cart.applied_discounts:
            print(f"Coupon '{coupon.code}' cannot be stacked with existing promotions.")
            return
        if not coupon.promo.is_eligible(cart):
            print(f"Cart is not eligible for coupon '{coupon.code}'.")
            return
        if not coupon.try_redeem():
            print(f"Coupon '{coupon.code}' has reached its global quota.")
            return

        coupon.promo.evaluate(cart)


if __name__ == "__main__":
    engine = PromotionEngine()
    engine.register_auto_promo(BuyXGetYFreePromo("BXGY_CLOTH", 2, 1, ProductCategory.CLOTHING))

    welcome_promo = PercentagePromo(
        "WELCOME50",
        Decimal("50"),
        Decimal("150"),
        FirstOrderSpecification() & MinCartValueSpecification(Decimal("300")),
        is_coupon=True,
        is_stackable=True,
    )
    engine.register_coupon(
        Coupon("WELCOME50", welcome_promo, 100, datetime.now(timezone.utc) + timedelta(days=30))
    )

    flash_promo = FlatDiscountPromo(
        "FLASH500",
        Decimal("500"),
        MinCartValueSpecification(Decimal("1000")),
        is_coupon=True,
        is_stackable=False,
    )
    flash_coupon = Coupon("FLASH500", flash_promo, 2, datetime.now(timezone.utc) + timedelta(days=1))
    engine.register_coupon(flash_coupon)

    # Scenario 1: Stackable auto BxGy + first-order coupon
    cart = Cart("user-alice", is_first_order=True)
    cart.add_item(CartItem("SKU-1", "Polo T-Shirt", ProductCategory.CLOTHING, Decimal("1200"), 1))
    cart.add_item(CartItem("SKU-2", "Linen Shirt", ProductCategory.CLOTHING, Decimal("1800"), 1))
    cart.add_item(CartItem("SKU-3", "Denim Jeans", ProductCategory.CLOTHING, Decimal("2500"), 1))
    engine.apply_promotions(cart, coupon_code="WELCOME50")
    print(f"Subtotal: ₹{cart.subtotal} | Discount: ₹{cart.total_discount} | Net: ₹{cart.net_total}")

    # Scenario 2: Multi-threaded flash-sale quota test (quota = 2, 10 competing buyers)
    with ThreadPoolExecutor(max_workers=10) as pool:
        results = list(pool.map(lambda _: flash_coupon.try_redeem(), range(10)))
    print(f"Flash quota test: {sum(results)} redeemed, {results.count(False)} rejected (limit=2)")
```

---

## 🗣️ Senior Interviewer Discussion & Trade-offs (Staff Level)

In a Staff-level interview, the coding round is only half the score—interviewers also probe how your design behaves when thousands of shoppers check out at once or when product teams add tricky rules. Use the table below to anchor each trade-off concisely.

| Question / Follow-up | Senior / Staff Engineering Defense |
| :--- | :--- |
| **"Discounts depend on order: ₹100 flat then 20% off gives a different total than 20% off then ₹100 flat. How do you resolve this?"** | Order matters because stacking is non-commutative. In production e-commerce, precedence is fixed by a **Business Priority Pipeline**: (1) Item/SKU manufacturer discounts reduce the item price first; (2) Category bundles such as BxGy apply next; (3) Cart-level percentage coupons calculate against the updated subtotal; (4) Flat or bank-payment cashback applies last to the remaining balance. |
| **"How do you prevent flash-sale coupon overselling across 50 container replicas?"** | In-memory `Interlocked.CompareExchange` or `threading.Lock` protects only a single server process. Across replicas, move the counter to **Redis** and run an atomic **Lua script** (`if redis.call('get', KEYS[1]) > 0 then return redis.call('decr', KEYS[1]) else return -1 end`) to reserve a slot before committing checkout in Postgres; if the order is abandoned within 15 minutes, release the slot with `INCRBY`. |
| **"How do you ensure discounts never cause a negative total or exploit round-trip refunds?"** | Every lane clamps its discount with `Math.Min(discount, remainingPayable)` (or `min(amount, self.net_total)` in Python). During returns, the refund engine credits the **net discounted price actually paid per SKU** (`CartItem.FinalPrice`) rather than the original sticker price, preventing buyers from returning a free BxGy item for full cash. |
| **"Why not use an external rules engine like Drools or JSON-Rules-Engine?"** | Heavy rule engines add garbage-collection pressure, reflection overhead, and latency spikes during peak sales. Teams at Swiggy and Amazon compile eligibility conditions into an **in-memory reusable tree of AND/OR rule checks** (an Abstract Syntax Tree or compiled C# `System.Linq.Expressions` delegate), achieving microsecond evaluation with zero network I/O. |
| **"How do you support complex user segmentation (for example, spent over ₹10,000 in the past 30 days)?"** | Enrich `EvaluationContext` with a pre-fetched `UserProfileSnapshot` from an edge cache (such as Redis or Aerospike) before running the pipeline. Each `IRuleSpecification` reads those cached attributes directly rather than firing live SQL queries inside the discount loop. |

### 🎙️ 45-Second Interview Talk Track: Defending Flash-Sale Concurrency

> "On a single server, my `Coupon.TryRedeem()` method prevents race conditions with a lock-free compare-and-swap loop in C# (and a `threading.Lock` in Python). That guarantees two threads can never claim the same last coupon slot.
>
> Once we scale horizontally across 50 containers, each node has its own memory, so I move the coupon quota into Redis as a single source of truth. Before committing an order, checkout runs a tiny Redis Lua script that checks if the remaining count is above zero and decrements it in one atomic step. If the shopper's payment fails or times out after 15 minutes, a compensating job increments the counter back so unused flash coupons return to the pool without overselling."
