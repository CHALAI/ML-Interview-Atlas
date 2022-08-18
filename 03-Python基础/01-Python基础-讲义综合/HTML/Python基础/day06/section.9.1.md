# 六. 总结

- ⽂件操作步骤
  - 打开

    ```python
    ⽂件对象 = open(⽬标⽂件, 访问模式)
    ```

  - 操作

    - 读

      ```python
      ⽂件对象.read()
      ⽂件对象.readlines()
      ⽂件对象.readline()
      ```

    - 写

      ```python
      ⽂件对象.write()
      ```

    - seek
    
  - 关闭
    
  ```python
    ⽂件对象.close()
  ```
  
- 主访问模式
  
  - w：写，⽂件不存在则新建该⽂件
  - r：读，⽂件不存在则报错
  - a：追加
  
  
  
- 文件和文件夹操作
  
  - 重命名：os.rename()
  
  - 获取当前⽬录：os.getcwd()
  
  - 获取⽬录列表：os.listdir()
