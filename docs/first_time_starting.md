# First time starting I2C Commander

In this tutorial we will walk through an example of communicating with the
[BMP581](https://www.bosch-sensortec.com/en/products/environmental-sensors/pressure-sensors/bmp581), temperature and
pressure sensor. Here is a picture of the _I2CDriver_ dongle and the _BMP581_ breakout board connected together.

![](images/dongle-and-device.png)

Now lets open _I2CC_ application. This first time you open you will
be prompted to configure i2c dongle.

![](images/i2cc-welcome-window.png)

We will then proceed to connect to the dongle (in our case I2CDriver one)

![](images/dongle-connect-window.png)

Now we are ready to use _I2C Commander_.

![](images/default-window.png)

In the lower right corner you can see that we are using I2CDriver dongle connected on serial port `/dev/ttyUSB0`. 

![](images/serial-port-to-dongle.png)

When you close I2C Commander current position on the screen, windows
dimensions, last used I2C dongle and so on are recorded in a persistent 
application state. Then when you start it next time most of its state 
will be restored to how it looked right at the moment it was closed the 
last time. This includes reconnecting to the I2C dongle. At that point 
if that dongle is not available you will be prompted to select new 
dongle.

![](images/dongle-reconnect-error.png)