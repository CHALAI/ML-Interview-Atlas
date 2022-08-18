# 遍历

通过for ... in ... 我们可以遍历字符串、列表、元组、字典等

**注意python语法的缩进**

## 1. 字符串遍历

```python
>>> a_str = "hello itcast"
>>> for char in a_str:
...     print(char,end=' ')
...
h e l l o   i t c a s t
```

## 2. 列表遍历

```python
>>> a_list = [1, 2, 3, 4, 5]
>>> for num in a_list:
...     print(num,end=' ')
...
1 2 3 4 5
```

## 3. 元组遍历

```python
>>> a_turple = (1, 2, 3, 4, 5)
>>> for num in a_turple:
...     print(num,end=" ")
1 2 3 4 5
```
## 4. 字典遍历

#### <1> 遍历字典的key（键）

![](../Images/Snip20160815_297.png)


#### <2> 遍历字典的value（值）

![](../Images/Snip20160815_298.png)

#### <3> 遍历字典的项（元素）

![](../Images/Snip20160815_299.png)

#### <4> 遍历字典的key-value（键值对）

![](../Images/Snip20160815_300.png)

## 4. 想一想，如何实现带下标索引的遍历

```python
>>> chars = ['a', 'b', 'c', 'd']
>>> i = 0
>>> for chr in chars:
...     print("%d %s"%(i, chr))
...     i += 1
...
0 a
1 b
2 c
3 d
```

## **字典的扩展**
## 有序字典:OrderDcit 

我们先看一段代码, 此代码运行在 Python3.5 版本中:

```python
# 创建无序字典
my_dict = dict()
# 向字典中添加元素
my_dict['one'] = 1
my_dict['two'] = 2
my_dict['three'] = 3
my_dict['four'] = 4
print(my_dict)
```

输出结果(不固定):

```python
{'three': 3, 'two': 2, 'four': 4, 'one': 1}
```

输出结果并不是按照我们创建字典、添加元素的顺序输出, 这是由于 dict 是无序的. 如果我们想最终打印输出的顺序和我们操作时的顺序保持一致, 我们就需要使用有序字典:

```python
from collections import OrderedDict

# 创建有序字典
my_dict = OrderedDict()
# 向字典中添加元素
my_dict['one'] = 1
my_dict['two'] = 2
my_dict['three'] = 3
my_dict['four'] = 4
print(my_dict)
```

输出结果:

```python
OrderedDict([('one', 1), ('two', 2), ('three', 3), ('four', 4)])
```



在 Python3.6 版本中, dict 字典已经经过优化, 变为有序字典. 并且字典所占用的内存占用减少了20％到25％. 

第一段代码在 Python3.6 运行下, 输出结果如下:

```python
{'one': 1, 'two': 2, 'three': 3, 'four': 4}
```

