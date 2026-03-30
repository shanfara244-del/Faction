// ut4_frozenmap.shader — custom shaders for FrozenMap

// ==================== SKY ====================
textures/ut4_frozenmap/sky
{
	qer_editorimage textures/ut4_frozenmap/sky.tga
	surfaceparm sky
	surfaceparm noimpact
	surfaceparm nomarks
	q3map_sunExt 1.0 0.95 0.85 200 135 60 3 16
	q3map_skylight 100 4
	skyparms - - -
}

// ==================== FLOOR ====================
textures/ut4_frozenmap/floor01
{
	{
		map textures/ut4_frozenmap/floor01.tga
	}
	{
		map $lightmap
		blendfunc filter
	}
}

// ==================== WALLS ====================
textures/ut4_frozenmap/wall01
{
	{
		map textures/ut4_frozenmap/wall01.tga
	}
	{
		map $lightmap
		blendfunc filter
	}
}

textures/ut4_frozenmap/wall_red
{
	{
		map textures/ut4_frozenmap/wall_red.tga
	}
	{
		map $lightmap
		blendfunc filter
	}
}

textures/ut4_frozenmap/wall_blue
{
	{
		map textures/ut4_frozenmap/wall_blue.tga
	}
	{
		map $lightmap
		blendfunc filter
	}
}

// ==================== CEILING ====================
textures/ut4_frozenmap/ceil01
{
	{
		map textures/ut4_frozenmap/ceil01.tga
	}
	{
		map $lightmap
		blendfunc filter
	}
}

// ==================== DETAILS ====================
textures/ut4_frozenmap/pillar01
{
	{
		map textures/ut4_frozenmap/pillar01.tga
	}
	{
		map $lightmap
		blendfunc filter
	}
}

textures/ut4_frozenmap/crate01
{
	{
		map textures/ut4_frozenmap/crate01.tga
	}
	{
		map $lightmap
		blendfunc filter
	}
}
