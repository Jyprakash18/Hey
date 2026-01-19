from motor.motor_asyncio import AsyncIOMotorClient
from umongo import Instance, Document, fields
from config import DB_URI, DB_NAME
import time


client = AsyncIOMotorClient(DB_URI)
db = client[DB_NAME]
instance = Instance.from_db(db)


@instance.register
class Users(Document):
    user_id = fields.IntegerField(attribute="_id", required=True)
    joined_at = fields.FloatField(default=time.time)

    class Meta:
        collection_name = "users"


@instance.register
class Services(Document):
    service_name = fields.StrField(required=True)
    description = fields.StrField(default="")
    group_ids = fields.ListField(fields.IntegerField(), default=[])
    plans = fields.DictField(default={})
    created_at = fields.FloatField(default=time.time)

    class Meta:
        collection_name = "services"


@instance.register
class Subscriptions(Document):
    user_id = fields.IntegerField(required=True)
    service_id = fields.ObjectIdField(required=True)
    pay_id = fields.StrField(default="")
    expiry = fields.FloatField(required=True)
    added_at = fields.FloatField(default=time.time)

    class Meta:
        collection_name = "subscriptions"


@instance.register
class Temps(Document):
    user_id = fields.IntegerField(required=True)
    service_id = fields.ObjectIdField(required=True)
    plan_duration = fields.StrField(required=True)
    order_id = fields.StrField(required=True)

    class Meta:
        collection_name = "temps"


users_data = db.users
services_data = db.services
subscriptions_data = db.subscriptions
temps_data = db.temps


async def add_user(user_id: int):
    user = await Users.find_one({"_id": user_id})
    if not user:
        new_user = Users(user_id=user_id, joined_at=time.time())
        await new_user.commit()
        return True
    return False


async def get_all_users():
    users = []
    async for user in Users.find():
        users.append(user.user_id)
    return users


async def add_service(service_name: str, description: str, group_ids: list, plans: dict):
    service = Services(
        service_name=service_name,
        description=description,
        group_ids=group_ids,
        plans=plans,
        created_at=time.time()
    )
    await service.commit()
    return service.pk


async def get_service(service_id):
    service = await Services.find_one({"_id": service_id})
    return service


async def get_all_services():
    services = []
    async for service in Services.find():
        services.append(service)
    return services


async def add_subscription(user_id: int, service_id, pay_id: str, expiry: float):
    subscription = Subscriptions(
        user_id=user_id,
        service_id=service_id,
        pay_id=pay_id,
        expiry=expiry,
        added_at=time.time()
    )
    await subscription.commit()
    return subscription.pk


async def get_user_subscriptions(user_id: int):
    subscriptions = []
    async for subscription in Subscriptions.find({"user_id": user_id}):
        subscriptions.append(subscription)
    return subscriptions


async def get_subscription_by_service(user_id: int, service_id):
    subscription = await Subscriptions.find_one({"user_id": user_id, "service_id": service_id})
    return subscription


async def delete_subscription(subscription_id):
    subscription = await Subscriptions.find_one({"_id": subscription_id})
    if subscription:
        await subscription.delete()
        return True
    return False


async def get_all_subscriptions():
    subscriptions = []
    async for subscription in Subscriptions.find():
        subscriptions.append(subscription)
    return subscriptions


async def add_temp_payment(user_id: int, service_id, plan_duration: str, order_id: str):
    temp = Temps(
        user_id=user_id,
        service_id=service_id,
        plan_duration=plan_duration,
        order_id=order_id
    )
    await temp.commit()
    return temp.pk


async def get_temp_payment(order_id: str):
    temp = await Temps.find_one({"order_id": order_id})
    return temp


async def delete_temp_payment(temp_id):
    temp = await Temps.find_one({"_id": temp_id})
    if temp:
        await temp.delete()
        return True
    return False


async def get_total_users_count():
    count = await Users.count_documents({})
    return count


async def get_total_services_count():
    count = await Services.count_documents({})
    return count


async def get_total_subscriptions_count():
    count = await Subscriptions.count_documents({})
    return count
