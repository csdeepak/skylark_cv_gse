"""How long would fine-tuning take on this CPU?"""
import time, torch, timm
torch.set_num_threads(10)
for n in ('resnet18.a1_in1k', 'convnext_nano.in12k_ft_in1k'):
    m = timm.create_model(n, pretrained=False, num_classes=8).train(); x = torch.randn(16, 3, 64, 512)
    o = torch.optim.SGD(m.parameters(), 1e-3)
    for i in range(4):
        if i == 1: t = time.time()
        m(x).sum().backward(); o.step(); o.zero_grad()
    s = 48/(time.time()-t); print(n, round(s, 1), 'img/s; 5 folds x 12 epochs =', round(1916*60/s/60), 'min')
