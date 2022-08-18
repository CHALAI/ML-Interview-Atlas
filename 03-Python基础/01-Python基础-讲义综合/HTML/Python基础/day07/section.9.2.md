## 封装

封装就是隐藏内部实现的细节,只保留功能接口



下面我们对洗衣机进行分装实现:

![](../Images/a23.png)

```python
class WashMachine:
    def __init__(self, brand, capacity):
        '''
        初始化
        :param brand: 品牌
        :param capacity:  容量
        '''
        self.brand = brand
        self.capacity = capacity
        # 是否关闭
        self.hasClosed = False
        # 模式 0:默认模式 1:轻揉模式  2:狂揉模式
        self.__mode = 0
        # 马达转速
        self.motorSpeed = 0

    def openDoor(self):
        self.hasClosed = False
        print('打开洗衣机门')

    def closeDoor(self):
        self.hasClosed = True
        print('关闭洗衣机门')

    def setMode(self,mode):
        '''
        调节模式
        :param mode:
        :return:
        '''
        if mode !=1 and mode !=2:
            print('设置模式错误')
        else:
            self.__mode = mode

    def __setMotorSpeed(self,speed):
        '''
        设置马达的转速
        :param speed:  1000: 轻揉模式  2000:狂揉模式
        :return:
        '''
        self.motorSpeed = speed


    def wash(self):
        if not self.hasClosed:
            # 洗衣机门是否关闭 ,没有关闭  提示
            print('请关闭洗衣机门,哔哔哔哔...')
        elif self.__mode==0:
            print('请设置模式')
        else:
            # 关闭了  执行下面的操作
            print('放水...')
            print('放满了...')
            if self.__mode==1:
                print('轻揉模式,洗内衣')
                # 调节马达转速
                self.__setMotorSpeed(1000)
                print('马达转速:{}'.format(self.motorSpeed))
                print('开始洗...')
            elif self.__mode==2:
                print('狂揉模式,洗外套')
                # 调节马达抓霉素
                self.__setMotorSpeed(2000)
                print('马达转速:{}'.format(self.motorSpeed))
                print('开始洗...')

            print('洗完了')
```

- 属性封装
  - __mode 模式只能在洗衣机内部通过setMode方法修改
- 方法封装
  - __setMotorSpeed设置马达转速只能在内部自动调用

>封装的范围:
>
>1.封装属性 2.封装成方法/函数 3.封装成类 4.封装模块和包



