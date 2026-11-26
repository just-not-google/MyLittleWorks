import requests
from typing import Optional, Dict
from tender_node.data.keys import CHECKO_API_KEY
from tender_node.data.constants import CHECKO_URL
from tender_node.data.errors import CheckoRequestError
from tender_node.data.phrases import ERROR_TEXT_4
from .error_decorators import possibility_multiple_attempts


@possibility_multiple_attempts()
def _request_logic(params: Dict) -> Optional[str]:
    response = requests.get(
        url=CHECKO_URL,
        params=params
    )

    if response.status_code == 200:
        return response.json()["data"]
    else:
        raise CheckoRequestError(ERROR_TEXT_4)

def getting_info_about_org(your_params: Dict) -> Optional[Dict]:
    params = {"key": CHECKO_API_KEY}
    params.update(your_params)
    data = _request_logic(params=params )
    return data