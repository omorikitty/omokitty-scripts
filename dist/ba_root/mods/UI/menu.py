from dataclasses import dataclass

from efro.dataclassio import ioprepped
from bacommon.docui.routes import DocUIRoute, family_members
import bacommon.docui.v2 as dui2
from bacommon.langstr import LangStrSpecValue
import babase
import baclassic


# 1. Routes: one family class, one dataclass per page (fields
# are the page's args).
class MyRoute(DocUIRoute):
    @classmethod
    def get_route_types(cls) -> tuple[type[DocUIRoute], ...]:
        return family_members(AnyMyRoute)


@ioprepped
@dataclass
class Rules(MyRoute, path='/myplugin/rules'):
    pass


AnyMyRoute = Rules


# 2. A handler serving them (everything else goes to super()).
class MyHandler(baclassic.HostUIHandler):
    def fulfill_request(self, request, client_id):
        try:
            route = MyRoute.from_request(request)
        except Exception:
            return super().fulfill_request(request, client_id)
        assert isinstance(route, Rules)
        lit = LangStrSpecValue.literal
        return dui2.Response(
            page=dui2.Page(
                title=lit(''),
                center_vertically=True,  # Centra verticalmente el contenido en la pantalla
                rows=[
                    dui2.Section(
                        title=lit('In Development.'),
                        title_color=(1.0, 1.0, 0.2, 1.0),
                        title_align=dui2.HAlign.CENTER,
                        rows=[],
                    ),
                ],
            )
        )


# 3. Plug in: the handler, plus a button opening the page
# (alongside the default ones).
classic = babase.app.classic
if classic is not None:
    print('UI loading...')
    host_ui = classic.host_ui
    host_ui.handler = MyHandler()
    host_ui.set_buttons(
        host_ui.get_buttons() + [baclassic.HostUIButton(label='Shop', browse=Rules().browse())]
    )
