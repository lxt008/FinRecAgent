import json
import random
from typing import Any

from faker import Faker

# 安装依赖：pip install faker
fake = Faker('zh_CN')

def generate_users(count: int = 50) -> list[dict[str, Any]]:
    """生成用户数据"""
    users = []
    for i in range(count):
        users.append({
            "id": i + 1,
            "name": fake.name(),
            "email": fake.email(),
            "phone": fake.phone_number(),
            "city": fake.city(),
            "age": random.randint(18, 65),
            "created_at": fake.date_time_between(
                start_date='-2y', end_date='now'
            ).isoformat()
        })
    return users

def generate_orders(user_ids: list[int], count: int = 100) -> list[dict[str, Any]]:
    """生成订单数据"""
    statuses = ['pending', 'paid', 'shipped', 'delivered', 'cancelled']
    orders = []
    for i in range(count):
        orders.append({
            "order_id": f"ORD-{i+1:06d}",
            "user_id": random.choice(user_ids),
            "amount": round(random.uniform(10, 5000), 2),
            "status": random.choice(statuses),
            "items": random.randint(1, 10),
            "created_at": fake.date_time_between(
                start_date='-1y', end_date='now'
            ).isoformat()
        })
    return orders

def generate_products(count: int = 30) -> list[dict[str, Any]]:
    """生成商品数据"""
    categories = ['电子产品', '服装', '食品', '图书', '家居']
    products = []
    for i in range(count):
        products.append({
            "product_id": f"P-{i+1:04d}",
            "name": fake.catch_phrase(),
            "category": random.choice(categories),
            "price": round(random.uniform(10, 2000), 2),
            "stock": random.randint(0, 500),
            "rating": round(random.uniform(1, 5), 1)
        })
    return products

if __name__ == "__main__":
    # 生成数据
    users = generate_users(50)
    user_ids = [u["id"] for u in users]
    orders = generate_orders(user_ids, 100)
    products = generate_products(30)
    
    # 保存到JSON文件
    with open('users.json', 'w', encoding='utf-8') as f:
        json.dump(users, f, ensure_ascii=False, indent=2)
    with open('orders.json', 'w', encoding='utf-8') as f:
        json.dump(orders, f, ensure_ascii=False, indent=2)
    with open('products.json', 'w', encoding='utf-8') as f:
        json.dump(products, f, ensure_ascii=False, indent=2)
    
    print("✅ 测试数据生成完成！")
    print(f"  - 用户: {len(users)} 条")
    print(f"  - 订单: {len(orders)} 条")
    print(f"  - 商品: {len(products)} 条")