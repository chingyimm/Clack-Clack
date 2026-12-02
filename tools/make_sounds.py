"""合成机械键盘"哒哒"音效：不需要任何第三方库，纯标准库实现。"""
import wave, math, random, array, os

SR = 44100

def click(seed, pitch=1.0, length=0.06, body=0.55):
    random.seed(seed)
    n = int(SR * length)
    buf = array.array('h')
    # 两个分量：高频瞬态 + 低频"闷响"
    for i in range(n):
        t = i / SR
        env_t = math.exp(-t * 140)            # 清脆瞬态衰减
        env_b = math.exp(-t * 28) * body      # 木质回弹
        noise = random.uniform(-1, 1)
        thock = math.sin(2 * math.pi * 150 * pitch * t) * 0.6
        pluck = math.sin(2 * math.pi * 900 * pitch * t) * 0.25
        v = (noise * env_t * 0.8 + thock * env_b + pluck * env_b) * 0.55
        v = max(-1.0, min(1.0, v))
        buf.append(int(v * 30000))
    return buf

def save(path, data):
    w = wave.open(path, 'wb')
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(data.tobytes()); w.close()

os.makedirs('sounds', exist_ok=True)
variants = [(11, 1.0), (22, 1.12), (33, 0.92), (44, 1.05)]
for idx, (seed, pitch) in enumerate(variants, 1):
    save(f'sounds/clack_{idx}.wav', click(seed, pitch))
print('生成', len(variants), '个音效')
