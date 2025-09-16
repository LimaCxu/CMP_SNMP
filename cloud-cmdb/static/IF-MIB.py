# coding:utf-8
import time

import tornado.web
import tornado.ioloop
import tornado.httpserver
import tornado.options
import os
import datetime

from tornado.web import RequestHandler
from tornado.options import define, options
from tornado.websocket import WebSocketHandler


define("port", default=8002, type=int)

class IndexHandler(RequestHandler):
    def get(self):
        self.render("index.html")

class ChatHandler(WebSocketHandler):

    users = set()  # 用来存放在线用户的容器

    def open(self):
        self.users.add(self)  # 建立连接后添加用户到容器中
        for u in self.users:  # 向已在线用户发送消息
            u.write_message(u"[%s]-[%s]-进入聊天室" % (self.request.remote_ip, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

    def on_message(self, message):
        i = 1
        num = 1000
        device_id = 1
        temple_id = 2

        self.loop = tornado.ioloop.PeriodicCallback(lambda: self.check_msg(device_id, temple_id), num,)
        self.loop.start()
        # for u in self.users:  # 向在线用户广播消息
        # while True:
        #     self.write_message(u"[%s]-[%s]-说：%s" % (self.request.remote_ip, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), message))
        #     time.sleep(1)

    def check_msg(self, device_id, temple_id):
        now_time = int(time.time())

        # time.sleep(4)
        for i in range(4):
            if i < 3:
                self.write_message(u"[%s]-[%s]-说：%s %s" % (self.request.remote_ip, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), temple_id, 0))
            else:
                self.write_message(u"[%s]-[%s]-说：%s %s" % (
                self.request.remote_ip, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), temple_id,
                temple_id + 1))
            if i<3:
                time.sleep(1)


        # if int(time.time()) == now_time+4:
        #     last = int(now_time)+1
        #     self.write_message(u"[%s]-[%s]-说：%s %s" % (self.request.remote_ip, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), temple_id, int(time.time())))

    def on_close(self):
        self.users.remove(self) # 用户关闭连接后从容器中移除用户
        for u in self.users:
            u.write_message(u"[%s]-[%s]-离开聊天室" % (self.request.remote_ip, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

    def check_origin(self, origin):
        return True  # 允许WebSocket的跨域请求

if __name__ == '__main__':
    tornado.options.parse_command_line()
    app = tornado.web.Application([
            (r"/", IndexHandler),
            (r"/chat", ChatHandler),
        ],
        static_path = os.path.join(os.path.dirname(__file__), "static"),
        template_path = os.path.join(os.path.dirname(__file__), "templates"),
        debug = True
        )
    http_server = tornado.httpserver.HTTPServer(app)
    http_server.listen(options.port)
    tornado.ioloop.IOLoop.current().start()