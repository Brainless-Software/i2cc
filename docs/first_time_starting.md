# First time starting I2C Commander

In this tutorial we will walk through an example of communicating with
the [BMP581](https://www.bosch-sensortec.com/en/products/environmental-sensors/pressure-sensors/bmp581), temperature and
pressure sensor. Here is a picture of the _I2CDriver_ dongle and the _BMP581_ breakout board connected together.

![](images/dongle-and-device.png)

Now let's open the _I2CC_ application. The first time you open it, you
will be prompted to configure the I2C dongle.

![](images/i2cc-welcome-window.png)

We will then proceed to connect to the dongle (in our case, an I2CDriver)

![](images/dongle-connect-window.png)

Now we are ready to use _I2C Commander_.

![](images/default-window.png)

In the lower right corner you can see that we are using I2CDriver dongle connected on serial port `/dev/ttyUSB0`.

![](images/serial-port-to-dongle.png)

When you close I2C Commander, the current position on the screen, window
dimensions, last used I2C dongle, and so on are recorded in a persistent
application state. Then, the next time you start it, most of its state
will be restored to how it looked at the moment it was last closed.
This includes reconnecting to the I2C dongle. At that point,
if that dongle is not available, you will be prompted to select a new
dongle.

![](images/dongle-reconnect-error.png)