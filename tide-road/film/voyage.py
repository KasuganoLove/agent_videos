from tempest import storm,skyrail

def make(world):
    if world.route.era==5:storm(world)
    elif world.route.era==6:skyrail(world)
    else:
        from landfall import city,beacon
        (city if world.route.era==7 else beacon)(world)
