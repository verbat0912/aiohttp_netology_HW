import json
from aiohttp import web
from models import init_orm, close_orm, AsyncSession, Ads
from sqlalchemy.exc import IntegrityError

async def orm_context(app: web.Application):
    print("START")
    await init_orm()
    yield
    await close_orm()
    print("FINISH")

@web.middleware
async def session_middleware(request: web.Request, handler):
    async with AsyncSession() as session:
        request.session = session
        result = await handler(request)
        return result

def create_error(error_cls, error_message: str | dict | list):
    error = json.dumps({"error": error_message})
    return error_cls(
        text=error,
        content_type="application/json",
    )


async def get_ads_by_id(session:AsyncSession, ads_id: int):
    ads = await session.get(Ads, ads_id)
    if ads is None:
        raise create_error(web.HTTPNotFound, "Ads not found")
    return ads

async def add_ads(session: AsyncSession, ads:Ads):
    try:
        session.add(ads)
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise create_error(web.HTTPConflict, "Ads already exists")




class AdsVeiw(web.View):

    @property
    def session(self) -> AsyncSession:
        return self.request.session

    @property
    def ads_id(self) -> int:
        return int(self.request.match_info["ads_id"])

    async def get_ads(self) -> Ads:
        return await get_ads_by_id(self.session, self.ads_id)

    async def get(self):
        ads = await self.get_ads()
        return web.json_response(ads.dict)

    async def post(self):
        json_data = await self.request.json()
        ads = Ads(
            title=json_data["title"],
            description=json_data["description"],
            creator_name=json_data["creator_name"]
        )
        await add_ads(self.session, ads)
        return web.json_response(ads.id_dict)

    async def path(self):
        ads = await self.get_ads()
        json_data = await self.request.json()
        if "title" in json_data:
            ads.title = json_data["title"]
        if "description" in json_data:
            ads.description = json_data["description"]
        await add_ads(self.session, ads)
        return web.json_response(ads.dict)

    async def delete(self):
        ads = await self.get_ads()
        await self.session.delete(ads)
        await self.session.commit()
        return web.json_response({"status": "deleted"})

app = web.Application()
app.cleanup_ctx.append(orm_context)
app.middlewares.append(session_middleware)

app.add_routes([
    web.post(r"/ads", AdsVeiw),
    web.get(r"/ads/{ads_id:\d+}", AdsVeiw),
    web.patch(r"/ads/{ads_id:\d+}", AdsVeiw),
    web.delete(r"/ads/{ads_id:\d+}", AdsVeiw),
])

web.run_app(app)