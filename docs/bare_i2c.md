# Basic Register Read and Write Commands

Clicking the _Scan_ button performs a scan for devices on the I2C bus, at which point they appear in the dropdown box.

![](images/scan.png)

The application always operates within the context of a project. The **_default_** project is, as the name suggests, the default project. It 
is created the first time you run I2CC and cannot be deleted. Other user-defined projects can be deleted at will.
Almost everything you see on the screen is automatically saved in the open project, including window geometry,
register values, custom commands, and so on. Thus, when you close and reopen the application, you should 
see almost exactly what you saw when you closed it. A new project can be created by going to _File_ → _New Project_.

The currently active project is shown in the lower-left corner.

![](images/where-is-project.png)

The default clock speed is 100 kHz, but you can select a higher value in the `Speed` dropdown box. Note that at higher speeds
you may need to lower the value of the pull-up resistor. Different dongles may support different clock speeds and pull-up resistor values.

![](images/speed-and-pullup.png)

At device address 0x47, I have a
[BMP581](https://www.bosch-sensortec.com/en/products/environmental-sensors/pressure-sensors/bmp581)
temperature and pressure sensor. The register at address 0x01 holds the ASIC ID, which according to the documentation should be
`0b01010000`. Enter `1` into the _Addr:_ field and click `Read Register` or simply press `Enter`. Note that values in
the _Addr:_ field are always interpreted as hexadecimal. You can also enter them with the `0x` prefix to be more explicit.

![](images/read-register-input.png)

As a result, at the bottom of the window you will see the exact bits exchanged in the transactions between master and slave.

![](images/read-register-transaction-data.png)

Bits highlighted in yellow were sent from the master to the slave; bits in pink were sent from the slave to the master. The letters `S`
and `P` represent the start and stop conditions, respectively.
`Sr` is a restart condition. `W` indicates that the master is writing to the slave, and
`R` indicates that the master is reading from the slave. `Ack` is an acknowledgment from either device. A `Nack` can also
occur and will appear in bright red. You can find more details on how data is transferred on the wire in
"[A Basic Guide to I2C](https://www.ti.com/lit/an/sbaa565/sbaa565.pdf)", a PDF document maintained by Texas Instruments.

First, let's note that the register read operation was not done in a single transaction but in two. The reason is that some devices do not support the `Sr` restart condition, so we accommodate this lowest common denominator. That is not to say that you cannot perform transactions with a restart condition—you can, and that will be described later in the documentation.

Let's parse this particular transaction. Going from left to right, the transaction opens with a start condition `S`
followed by a slave device address `1000111`, which in hex is 0x47—exactly what you see in the dropdown box for
_I2C Device Address_ after clicking _Scan_. This address is 7 bits wide and is followed by a
`W` bit indicating that the master intends to write to the slave. The slave responds with `Ack`, and the master then
sends one full byte: `00000001`. This is the address of the register we intend to read. Next, we see `P`, indicating the stop condition that concludes this transaction. To visually separate transactions, we also show a `￭` spacer. Then we see a new start
condition `S` followed again by the slave device address `1000111`, now followed by a read bit
`R`. The slave responds with `Ack`, and the master releases the data line, allowing the slave to drive it. The master, however, continues
to drive the clock line. The slave then responds with the byte `01010000`, now driving the data line while the master
listens. In turn, the master responds with `Ack` and a stop condition `P`, at which point it stops driving both the clock
and data lines. This concludes the register read operation, which consists of two transactions.

In the leftmost panel, you will see the results of reading that register, both in hex and binary.

![](images/read-register-results.png)

Indeed, you can see that the value of this register is `0b01010000`, as per the specification for this device.

The register at 0x01, however, is read-only, so we cannot use it to demonstrate a write operation. Register 0x36 is read/write and
controls oversampling and the selection of whether to also measure pressure (temperature measurements are always enabled). To set
oversampling rates to ×1 for both pressure and temperature and enable pressure measurement, we need to write
`0b01000000` into this register. To do so, enter `0b01000000` into the _Value:_ field and `0x36` into _Addr:_ and press
the `Write Register` button.

![](images/write-register-input.png)

Note that the value must be entered with a prefix—either `0x` or `0b` for hexadecimal or binary formats, respectively.

At the bottom, you will see the raw bit-by-bit transaction.

![](images/write-register-transaction-data.png)

The written value is also shown in the results panel for this register.

![](images/write-register-results.png)

Now that there is more than one register in the results panel, it might make sense to re-read all of them by
clicking the _Re-Read All_ button. Double-clicking any row will also re-read the selected register.

A right-click opens a context menu.

![](images/results-panel-context-menu.png)

The option _Remove from results panel_ removes the selected row, and _Clear results panel_ removes all rows. We will
see what _Define register_ does in the next page of this tutorial.

## Multibyte Registers

In the BMP581, all registers hold one byte and their addresses fit into one byte. If you request to read two or more bytes
for a given register, different things can happen depending on the make and model of the slave device. Sometimes it will
simply return the same byte as many times as you requested. In the case of the BMP581, it actually returns the values of
subsequent registers. For example, register `0x02` holds the ASIC revision ID, which is `0b00110010`. Let's request
a two-byte read for the register at address `0x01`.

![](images/read-register-two-bytes-input.png)

At the bottom of the application, you will see the following transaction log:

![](images/read-register-two-bytes-one-line-log.png)

You can see that the first returned value is for the register at address 0x01 and the second is for the register at address 0x02.
I2CC, however, cannot deduce that these bytes correspond to two different registers. Since we requested to read a
two-byte register at address 0x01, that is what it assumes. It is important to note that this behavior is
vendor-specific. You will need to read the documentation for your specific chip to understand what to expect.

## Wide Register Addresses

Just as we can read registers that hold multiple bytes, register addresses do not have to be one byte wide. Suppose
a device has so many registers that it needs more than one byte to address them, for example, two bytes. To trigger this,
enter the address in the _Addr:_ input field in hex, padding with zeroes if necessary so that the address value is 
unambiguously two or more bytes wide. For example, you can enter `0x0001`.

## Links

* [A Basic Guide to I2C](https://www.ti.com/lit/an/sbaa565/sbaa565.pdf) - I2C application note maintained by Texas
  Instruments.
* [BMP581](https://www.bosch-sensortec.com/en/products/environmental-sensors/pressure-sensors/bmp581) - sensor used in
  the example interaction above.