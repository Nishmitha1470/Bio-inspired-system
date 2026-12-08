import random
import math
FUNCTIONS={
    '+':(lambda a,b:a+b,2),
    '-':(lambda a,b:a-b,2),
    '*':(lambda a,b:a*b,2),
    '/':(lambda a,b:a/b if abs(b)>1e-6 else 1.0,2),
}
TERMINALS=['x','1.0','2.0','3.0']
MAX_ARITY=2
class SymbolicFormula:
    def __init__(self,head_length=5):
        self.head_length=head_length
        self.tail_length=head_length*(MAX_ARITY-1)+1
        self.length=self.head_length+self.tail_length
        head=[random.choice(list(FUNCTIONS.keys())+TERMINALS) for _ in range(self.head_length)]
        tail=[random.choice(TERMINALS) for _ in range(self.tail_length)]
        self.gene=head+tail
    def evaluate(self,x_list):
        nodes=[self.gene[0]]
        ptr=1
        i=0
        children={}
        while i<len(nodes):
            sym=nodes[i]
            if sym in FUNCTIONS:
                arity=FUNCTIONS[sym][1]
                children[i]=[]
                for _ in range(arity):
                    nodes.append(self.gene[ptr])
                    children[i].append(len(nodes)-1)
                    ptr+=1
            i+=1
        def compute(idx,x_val):
            sym=nodes[idx]
            if sym in FUNCTIONS:
                func=FUNCTIONS[sym][0]
                return func(compute(children[idx][0],x_val),compute(children[idx][1],x_val))
            elif sym=='x':
                return x_val
            else:
                return float(sym)
        return [compute(0,val) for val in x_list]
    def get_equation(self):
        nodes=[self.gene[0]]
        ptr=1
        i=0
        children={}
        while i<len(nodes):
            sym=nodes[i]
            if sym in FUNCTIONS:
                arity=FUNCTIONS[sym][1]
                children[i]=[]
                for _ in range(arity):
                    nodes.append(self.gene[ptr])
                    children[i].append(len(nodes)-1)
                    ptr+=1
            i+=1
        def format_str(idx):
            sym=nodes[idx]
            if sym in FUNCTIONS:
                return f"({format_str(children[idx][0])} {sym} {format_str(children[idx][1])})"
            return sym
        return format_str(0)
random.seed(10)
x_data=[-5.0+i*0.2 for i in range(51)]
y_true=[x**2+2*x+1 for x in x_data]
POP_SIZE=50
GENERATIONS=100
population=[SymbolicFormula(head_length=5) for _ in range(POP_SIZE)]
def fitness(formula):
    preds=formula.evaluate(x_data)
    mse=sum((yt-yp)**2 for yt,yp in zip(y_true,preds))/len(y_true)
    return 1000.0/(1.0+mse)
best_formula=max(population,key=fitness)
for gen in range(GENERATIONS):
    sorted_pop=sorted(population,key=fitness,reverse=True)
    new_pop=[sorted_pop[0],sorted_pop[1]]
    while len(new_pop)<POP_SIZE:
        p1=max(random.sample(population,3),key=fitness)
        p2=max(random.sample(population,3),key=fitness)
        child=SymbolicFormula(head_length=5)
        child.gene=p1.gene.copy()
        if random.random()<0.7:
            cut=random.randint(1,child.length-1)
            child.gene[cut:]=p2.gene[cut:]
        for idx in range(child.length):
            if random.random()<0.15:
                if idx<child.head_length:
                    child.gene[idx]=random.choice(list(FUNCTIONS.keys())+TERMINALS)
                else:
                    child.gene[idx]=random.choice(TERMINALS)
        new_pop.append(child)
    population=new_pop
    current_best=max(population,key=fitness)
    if fitness(current_best)>fitness(best_formula):
        best_formula=current_best
y_pred=best_formula.evaluate(x_data)
print("True Equation:      y = x^2 + 2*x + 1")
print("Discovered Formula: y =",best_formula.get_equation())
print(f"Accuracy Fitness:   {fitness(best_formula):.2f} / 1000")
print("\nSample Comparison (x | True y | Predicted y):")
for x_val,yt,yp in list(zip(x_data,y_true,y_pred))[::10]:
    print(f"  x = {x_val:5.1f}  |  True = {yt:6.2f}  |  Pred = {yp:6.2f}")
