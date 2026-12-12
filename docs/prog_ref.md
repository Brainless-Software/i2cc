# Programming language reference

Language used in the code for custom commands is Python 3.13. Below we describe in detail additional variables,
functions, and objects available to the developer of the custom commands that aid access to the I2C devices and their
registers.

## Variables

### **\_\_project_name\_\_**

Variable that holds the name of the current project.

### **\_\_command_name\_\_**

Variable that holds the name of the command that is executing.

### **\_\_device_address\_\_**

Integer variable that holds the I2C device address as selected in the GUI.

## Objects

### **ctx**

Context object that persists across the project session. A project session refers to the time period during which a given project
is active; for example, from the moment the application starts and a previously loaded project is loaded until
either the application closes or the user opens another project. The context object can be used to store arbitrary variables and
functions which become available to all custom commands. Assigning an arbitrary variable in the context `ctx`
creates it, and attempting to access a variable before it is assigned returns `None`.

```python
ctx.OSR = [1, 2, 4, 8, 16, 32, 64]
```

### **dut**

_Device Under Test_ (aka DUT) object used to access content of registers and 
their fields as defined in the _RegList_. For example

```python
dut.OSR_CONFIG  # the whole register
dut.OSR_CONFIG()  # bitarray of the whole register
dut.OSR_CONFIG.osr_p  # field osr_p in the OSR_CONFIG register
```

Normal register fields are always interpreted as numbers according to the fixed-point number definition in the register
model in RegList. To access the raw BitArray for a given field, append the `_raw` prefix.

```python
dut.OSR_CONFIG.osr_p_raw  # returns raw BitArray object for a field osr_p
```

### **regList**

Object that provides access to the register models. For example:

```python
regList.OSR_CONFIG()
# returns list of field names ['press_en', 'osr_p', 'osr_t']
```

```python
regList.OSR_CONFIG.osr_p(1) 
# returns enum matching numeric argument OSR_2x(1.0) or None
```

```python
regList.OSR_CONFIG.osr_p.OSR_4x
# accessing enum value associated with field `osr_p`. In this case OSR_4x
```

### **i2c**

Instance of `I2CTransactionBuilder`. You can find more about it 
[here](https://brainless-software.github.io/i2c_api/language/). It is used to 
construct arbitrary I2C transactions. For example

```python
data, is_success = (
    i2c.start().address().write(addr(regList.TEMP_DATA_XLSB))
        .restart().address().read(3).stop()
        .exec()
)
```

## Functions & Classes

### **read (...)**

This function takes one or more `dut` registers as arguments, reads 
their values from the connected device, and updates the in-memory registers 
with the read values. The reason for this is that any register 
in the `dut` object is an in-memory object that holds the last read value or a
default value. Calling this function allows us to update register objects 
in memory with register values as they are present in the live I2C device.
This function returns `None`.

```python
read(dut.OSR_CONFIG, dut.INT_CONFIG)
```

### **write (...)**

This function takes one or more registers as arguments and writes their 
in-memory content into the corresponding registers on the connected
I2C device. This function returns `None`.

```python
write(dut.OSR_CONFIG, dut.INT_CONFIG)
```

### **Variable**

Class `Variable` is a wrapper over any regular Python variable that adds various metadata that are used to build a GUI
dialog when the method `prompt_user(...)` is called. Its first argument is the value that is to be wrapped inside this class.
The other two arguments are optional:

* `valid_values` - array of possible values that can be assigned to the value contained inside. If not given, then any
  value can later be assigned to the variable inside.
* `name` - user-friendly name associated with this variable.

```python
Variable(1, valid_values=[1, 2, 4, 8, 16], name="Sampling rate")
```

### **prompt_user (...)**

Given its arguments, which are one or more instances of `Variable` (see above), this function constructs and presents a GUI input dialog
to the user. If the user clicks the `Ok` button in the dialog, then it returns an n-tuple of values selected by the user in the
order in which `Variable` objects were passed to this function. If user clicks the `Cancel` button, then the custom command terminates and 
subsequent code is not executed.

```python
offset, scale_factor, s_enabled, meas_enamed = prompt_user(
    Variable(1.0, name="Offset"),
    Variable(1, valid_values=[1, 2, 4, 8], name="Scale factor"),
    Variable(True, name="Enable scaling"),
    Variable(False, valid_values=[True, False], name="Enable measurements")
)
```

The example above builds a GUI dialog that looks like this:

![](images/prompt-user-example.png)

These GUI controls are formed according to the following logic:

```shell
if wrapped variable is boolean
    if valid_values is given
       show a drop-down box with `True` and `False` choices
    else
        show a checkbox
        
else if valid_values is given
    show a drop-down box with choices from the valid_values argument

else if wrapped variable is integer
    show a text input field and validate and constrain its content to be an integer

else if wrapped variable is float
    show a text input field and validate and constrain its content to be a float
    
else
    show a text input field with no validation and no constraints on its content
```

### **exit()**

Exits/terminates execution of a particular custom command. 
Code after this function call will not be executed.
This function returns `None`.

### **show(...)**

Brings up a popup window with the message passed to the `show(...)` function.
You can use it instead of `print(...)` if you do not want to add anything 
to the output console and just want to alert the user to some condition.

### **addr(...)**

Returns the address of a register from the `regList`. For example

```python
addr(regList.FIFO_CONFIG)
```

returns `0x16`.

### **U (n, [BitArray | int])**

This function interprets a list of either BitArray objects or integers as one large BitArray into a floating-point number
according to the fixed-point interpretation `U{w}.{n}`, where `{w}` is the width of the sum of all BitArray objects and `{n}` is $1/2^n$
scaling factor.

```python
temp_C = S(16, [
    dut.TEMP_DATA_MSB.temp_23_16_raw,
    dut.TEMP_DATA_LSB.temp_15_8_raw,
    dut.TEMP_DATA_XLSB.temp_7_0_raw
])
```

If the passed object is a BitArray, then it is concatenated into the resulting BitArray as is. If the object is an integer, then it is
converted into a BitArray first by assuming that the integer is an unsigned representation of one byte. This means that if a field
that is part of some larger number is one byte wide and is marked in the register definition as `U8.0`, then you do not have to
access raw BitArray data by adding the `_raw` suffix, and you can simply refer to the field by its name. In the example above, all
fields are `U8.0`, which means that the above code can be written more concisely as

```python
temp_C = S(16, [
    dut.TEMP_DATA_MSB.temp_23_16,
    dut.TEMP_DATA_LSB.temp_15_8,
    dut.TEMP_DATA_XLSB.temp_7_0
])
```

### **S (n, [BitArray | int])**

Same as function `U(...)` but it interprets the combined BitArray as a signed number.