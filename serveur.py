import asyncio
import cv2

from aiortc import VideoStreamTrack, RTCPeerConnection
from aiortc.contrib.signaling import TcpSocketSignaling
from av import VideoFrame


class WebcamVideoStreamTrack(VideoStreamTrack):

    
    def __init__(self, camera_id):
        super().__init__()
        self.web_cam = cv2.VideoCapture(camera_id)
        if not self.web_cam.isOpened():
          raise Exception("Impossible d'ouvrir la webcam")

    async def recv(self):

        pts, time_base = await self.next_timestamp()

        ret, frame = self.web_cam.read()

        if not ret:
            return None

        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        video_frame = VideoFrame.from_ndarray(frame, format="rgb24")
        video_frame.pts = pts
        video_frame.time_base = time_base

        return video_frame


async def setup_and_run_server(server_ip, server_port, webcam_id):

    signaling = TcpSocketSignaling(server_ip, server_port)

    connection = RTCPeerConnection()

    video_streamer = WebcamVideoStreamTrack(webcam_id)

   
    connection.addTrack(video_streamer)

    await signaling.connect()

    print("Serveur en attente du client...")

    
    offer = await signaling.receive()
    
    if offer is None:
      print("Aucune offre reçue")
      return

    await connection.setRemoteDescription(offer)

    
    answer = await connection.createAnswer()

    await connection.setLocalDescription(answer)

    
    await signaling.send(connection.localDescription)

    print("Streaming en cours...")

    while True:
        await asyncio.sleep(1)


async def main():

    ip_address = "127.0.0.1"
    port = 9999
    camera_id = 0

    await setup_and_run_server(ip_address, port, camera_id)


asyncio.run(main())