#!/usr/bin/env python
# -*-coding:utf-8-*-

import jwt
import shortuuid
from websdk.cache import get_cache
from websdk.base_handler import BaseHandler as SDKBaseHandler
from tornado.web import HTTPError
from websdk.jwt_token import AuthToken
from .my_verify import MyVerify


class BaseHandler(SDKBaseHandler):
    def __init__(self, *args, **kwargs):
        self.new_csrf_key = str(shortuuid.uuid())
        self.user_id, self.username, self.nickname, self.email, self.is_super = None, None, None, None, False
        self.is_superuser = self.is_super
        self.token_verify = True

        super(BaseHandler, self).__init__(*args, **kwargs)

