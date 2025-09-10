import sensor, image, time
import pyb
from LQ_Module import *
import json

sensor.reset()
sensor.set_pixformat(sensor.RGB565)
sensor.set_framesize(sensor.QVGA)
sensor.skip_frames(30)
sensor.set_auto_gain(False)

# 舵机类
class Servo:
    def __init__(self, chan, tim, full_angle, initial_angle=0):
        self.tim = tim
        self.period = 1000//tim.freq()
        self.full_angle = full_angle
        self.ch = tim.channel(chan, Timer.PWM, pulse_width_percent=self._angle_to_duty(initial_angle))
    def _angle_to_duty(self, angle):
        return int(
            (angle / self.full_angle) * (200 / self.period) + (50 / self.period)
        )
    def angle(self, a):
        self.ch.pulse_width_percent(self._angle_to_duty(a))

servo_range = {
    0: [90, 180],
    1: [90, 180],
    2: [90, 170],
}

# 舵机引脚配置，使用TIM2的CH1、CH2、CH3
tim = Timer(2, freq=200)
# 大臂
leg = Servo(1, tim, full_angle=180, initial_angle=servo_range[0][0])
# 小臂
arm = Servo(2, tim, full_angle=180, initial_angle=servo_range[1][0])
# 机械爪
claw = Servo(3, tim, full_angle=180, initial_angle=servo_range[2][0])

print("Start")

# 初始化
leg.angle(0)
arm.angle(10)
claw.angle(10)


while(True):
    flag = "Init"
    img = sensor.snapshot()
    img.lens_corr(1.8) # strength of 1.8 is good for the 2.8mm lens.
    for code in img.find_qrcodes():
        flag = code.payload()
        flag = flag[0]
        print(flag)

    """抓取操作"""
    # 抓取二维码所含有的信息为字符"1"
    if flag == "1":
        print("grab")

        """机械臂展开"""
        pyb.delay(1000)
        claw.angle(60)
        pyb.delay(1000)
        arm.angle(30)
        pyb.delay(400)
        leg.angle(60)
        arm.angle(90)
        pyb.delay(2000)


        """抓取物体"""
        claw.angle(10)
        pyb.delay(1000)


        """收回爪子"""
        leg.angle(0)
        arm.angle(20)
        pyb.delay(400)
        arm.angle(10)
        pyb.delay(1000)



    # 放置二维码所含有的信息为字符"0"
    if flag == "0":
        print("lay down")

        """伸展机械臂"""
        pyb.delay(1000)
        pyb.delay(1000)
        arm.angle(30)
        pyb.delay(400)
        leg.angle(60)
        arm.angle(90)
        pyb.delay(2000)

        """打开爪子"""
        claw.angle(60)
        pyb.delay(1000)

        """回归原始状态"""
        claw.angle(10)
        leg.angle(0)
        arm.angle(20)
        pyb.delay(400)
        arm.angle(10)
        pyb.delay(1000)










