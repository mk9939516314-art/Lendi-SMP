import os, sf
c=sf.connect(); os.makedirs("lendicore/lib",exist_ok=True)
names=[e.filename for e in c.listdir_attr("/plugins") if "geyser" in e.filename.lower() and e.filename.endswith(".jar")]
print("GEYSER JARS",names)
c.get("/plugins/"+names[0],"lendicore/lib/Geyser-Spigot.jar") if hasattr(c,"get") else open("lendicore/lib/Geyser-Spigot.jar","wb").write(c.open("/plugins/"+names[0]).read())
print("got",os.path.getsize("lendicore/lib/Geyser-Spigot.jar"))
