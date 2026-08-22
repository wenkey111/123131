import sys
if __name__ == "__main__":
    n = int(sys.stdin.readline().strip())
    max_num = 0
    x=0
    lis=[]
    for i in range(n):
        line = sys.stdin.readline().strip()
        values = list(map(int, line.split()))
        max_num=values[0]
        x=values[1]
        if max_num<=x:
            print("-1")
        else:
            for i in range(1,max_num+1):
                if i<=x:
                    lis.append(i)
                else:
                    lis.insert(2,i)
            lis_str=str(lis)
            l_s=lis_str.replace("[","")
            l_s1=l_s.replace("]","")
            l_s2=l_s1.replace(","," ")
            print(l_s2)