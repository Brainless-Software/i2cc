# I2C Language

Functions `read(...)` and `write(...)` perform register read and write 
operations respectively. And for each passed register they do that in one
(or two in case of `read(...)`) transaction. Sometimes, however, you need 
greater control over I2C operation. For example BMP581 chip can take
measurements in continuous mode, but results of let say temperature
measurement is placed into three registers. Reading each register in 
separate transaction may result in reading of register values from 
different measurements. However, reading all three registers in one
transaction guaranties that their values are latched to one single
measurement. We can do that with "domain specific language" for I2C 
protocol. You can find more information about it [here](https://brainless-software.github.io/i2c_api/language/).

So lets create a custom command `"Read temperature in one i2c transaction"`
with the following code

```python
# Read temperature in one i2c transaction
# This is to be used when sensor is in NORMAL or CONTINUOUS mode 
# so that register values can be latched to the last measurement operation.

# Reading 3 bytes for register TEMP_DATA_XLSB means reading three 
# registers TEMP_DATA_XLSB, TEMP_DATA_LSB and TEMP_DATA_MSB. 
data, is_success = (
    i2c.start().address().write(addr(regList.TEMP_DATA_XLSB))
        .restart().address().read(3).stop()
        .exec()
)

# Variable `data` is an array of arrays, one for each read(...) call.
# Since we have only one read operation `read(3)`, there is only 
# one element in the data array `data[0]`. That element is itself 
# array of three BitArrays corresponding to TEMP_DATA_XLSB, 
# TEMP_DATA_LSB and TEMP_DATA_MSB registers. That array needs to be
# reversed in order to form signed fixed point number,
# hence [::-1] which reverses that array.
tval = S(16, data[0][::-1])

print(f"Temperature = {tval:.2f} [C]")
```

Let us go over this code. Variable `i2c` is a implicitly provided to the 
user. It encapsulates I2C transaction builder, which chains method such as `start()`, `address()` and so on that correspond to different I2C frames.

* `i2c.start()` constructs start condition
* `i2c.start().address()` is start condition followed by an address frame; in this case acutall address value is pulled from larger context but explicit address can also be used, for example `ctx.start().address(0x42)`
* `i2c.start().address().write(...)` adds write flag and bytes to write.
  * `addr(...)` function returns integer address of passed register.
    * `addr(regList.TEMP_DATA_XLSB)` is 0x1D, address of `TEMP_DATA_XLSB` register.
* `i2c.start().address().write(...).restart()` inserts `Sr` restart condition.
* `...restart().address()` adds address frame one more time
* `...restart().address().read(3)` adds read bit and then master will read three bytes. This will correspond to reading register values for addresses 0x1D, 0x1E, 0x1F which are addresses of `TEMP_DATA_XLSB`, `TEMP_DATA_LSB` and `TEMP_DATA_MSB` registers respectively.
* `...restart().address().read(3).stop()` stop condition that concludes transaction definition.
* `....stop().exec()` executes transaction and returns a tuple of data that was read back and boolean flag indicating of transaction succeeded or failed.

You can also use this "language" to work with devices that do not support semantics of registers.

### Links
* [I2C Language](https://brainless-software.github.io/i2c_api/language/)