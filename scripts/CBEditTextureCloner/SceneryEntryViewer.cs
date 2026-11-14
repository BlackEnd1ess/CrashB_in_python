using CrashEdit.Crash;
using OpenTK.Graphics.OpenGL4;
using OpenTK.Mathematics;
using System.Drawing;
using System.Drawing.Imaging;
using System.Globalization;
using System.Text;

namespace CrashEdit.CE
{
    public class SceneryEntryViewer : BaseSceneryEntryViewer<SceneryEntry>
    {
        private List<SLSTPolygonID>? sortlist;

        public SceneryEntryViewer(NSF nsf, int world) : base(nsf, world)
        {
            //ExportSceneryTextures(@"D:\CrashTextures");
            ExportSceneryPLY(@"D:\CrashMeshes");
			ExportSceneryAtlas(@"D:\CrashMeshes");
			ExportSceneryUV(@"D:\CrashMeshes");
        }

        public SceneryEntryViewer(NSF nsf, IEnumerable<int> worlds) : base(nsf, worlds)
        {
            //ExportSceneryTextures(@"D:\CrashTextures");
            //ExportSceneryPLY(@"D:\CrashMeshes");
			ExportSceneryAtlas(@"D:\CrashMeshes");
			ExportSceneryUV(@"D:\CrashMeshes");
        }
        protected override void SetWorldOffset(SceneryEntry world)
        {
            if (world.IsSky)
            {
                world_offset = -render.Projection.Trans * GameScales.WorldC1;
                if (world.IsC3)
                    world_offset -= new Vector3(0x2000);
            }
            else
                world_offset = new Vector3(world.XOffset, world.YOffset, world.ZOffset);
        }

        protected void SetSortList(IEnumerable<SLSTPolygonID> sortlist)
        {
            if (sortlist != null)
                this.sortlist = new(sortlist);
            else
                this.sortlist = null;
        }

        protected override IEnumerable<IPosition> CorePositions
        {
            get
            {
                foreach (var world in GetWorlds())
                {
                    if (world == null)
                        continue;
                    Vector3 trans = new Vector3(world.XOffset, world.YOffset, world.ZOffset);
                    foreach (SceneryVertex vertex in world.Vertices)
                    {
                        Vector3 v_trans = (trans + new Vector3(vertex.X, vertex.Y, vertex.Z) * 16) / GameScales.WorldC1;
                        yield return new Position(v_trans.X, v_trans.Y, v_trans.Z);
                    }
                }
            }
        }

        protected override void CollectTPAGs()
        {
            foreach (var world in GetWorlds())
            {
                if (world == null)
                    continue;
                for (int i = 0, m = world.TPAGCount; i < m; ++i)
                {
                    tpages.AddTexturePage(world.GetTPAG(i));
                }
            }
        }

        protected override void RenderWorlds(bool sky)
        {
            // collect valid worlds
            var all_worlds = GetWorlds();
            _vao.TestReallocExtra(all_worlds.Sum(x => x?.IsSky == sky ? (x.Triangles.Count + x.Quads.Count * 2) * 3 : 0));


            // render stuff
            if (sortlist == null)
            {
                foreach (var world in all_worlds)
                {
                    if (world == null || world.IsSky != sky)
                        continue;
                    RenderWorld(world);
                }
            }
            else
            {
                SceneryEntry lastworld = null;
                foreach (var poly_id in sortlist)
                {
                    if (poly_id.World >= all_worlds.Count)
                        continue;
                    var world = all_worlds[poly_id.World];
                    if (world == null || world.IsSky != sky)
                        continue;
                    if (world != lastworld)
                    {
                        SetWorldOffset(world);
                        lastworld = world;
                    }
                    if (poly_id.State == 0)
                        RenderTriangle(world, poly_id.ID);
                    else
                        RenderQuad(world, poly_id.ID, poly_id.State);
                }
            }

            RenderPasses();
        }

        protected override void RenderWorld(SceneryEntry world)
        {
            SetWorldOffset(world);
            for (int i = 0; i < world.Triangles.Count; ++i)
            {
                RenderTriangle(world, i);
            }
            for (int i = 0; i < world.Quads.Count; ++i)
            {
                RenderQuad(world, i, 3);
            }
        }

		public void ExportSceneryUV(string outputFolder)
		{
			Directory.CreateDirectory(outputFolder);
			int worldNumber = 0;
			foreach (var world in GetWorlds())
			{
				if (world == null || world.IsSky)
					continue;
				var tiles = new List<SceneryAtlasTile>();
				var tileMap = new Dictionary<string, SceneryAtlasTile>();
				string MakeKey(ModelTexture info, bool isQuad,
					out int left, out int top, out int width, out int height)
				{
					int x1 = (int)info.X1, x2 = (int)info.X2;
					int x3 = (int)info.X3, x4 = (int)info.X4;
					int y1 = (int)info.Y1, y2 = (int)info.Y2;
					int y3 = (int)info.Y3, y4 = (int)info.Y4;
					left = Math.Min(x1, Math.Min(x2, x3));
					int right = Math.Max(x1, Math.Max(x2, x3));
					top = Math.Min(y1, Math.Min(y2, y3));
					int bottom = Math.Max(y1, Math.Max(y2, y3));
					if (isQuad)
					{
						left = Math.Min(left, x4);
						right = Math.Max(right, x4);
						top = Math.Min(top, y4);
						bottom = Math.Max(bottom, y4);
					}
					int pageWidth = 256 << (2 - info.ColorMode);
					left = Math.Clamp(left, 0, pageWidth);
					right = Math.Clamp(right, 0, pageWidth);
					top = Math.Clamp(top, 0, 128);
					bottom = Math.Clamp(bottom, 0, 128);
					width = right - left;
					height = bottom - top;
					int pageId = world.GetTPAG(info.Page);
					return $"{pageId}_{info.ColorMode}_{info.ClutX}_" +
						   $"{info.ClutY}_{info.BlendMode}_" +
						   $"{left}_{top}_{width}_{height}";
				}
				SceneryAtlasTile? GetTile(ModelTexture info, bool isQuad)
				{
					if (info.ColorMode < 0 || info.ColorMode > 2)
						return null;
					string key = MakeKey(info, isQuad,
						out int left, out int top,
						out int width, out int height);
					if (width <= 0 || height <= 0)
						return null;
					if (tileMap.TryGetValue(key, out var existing))
						return existing;
					int pageId = world.GetTPAG(info.Page);
					var chunk = nsf.GetEntry<TextureChunk>(pageId);
					if (chunk == null)
						return null;
					Bitmap bitmap = new Bitmap(
						width, height,
						System.Drawing.Imaging.PixelFormat.Format32bppArgb
					);
					for (int y = 0; y < height; y++)
					{
						for (int x = 0; x < width; x++)
						{
							int pixel = DecodeSceneryPixel(
								chunk.Data, left + x, top + y,
								info.ColorMode, info.ClutX,
								info.ClutY, info.BlendMode
							);
							bitmap.SetPixel(x, y, Color.FromArgb(pixel));
						}
					}
					var tile = new SceneryAtlasTile
					{
						Key = key,
						Image = bitmap,
						Left = left,
						Top = top
					};
					tiles.Add(tile);
					tileMap.Add(key, tile);
					return tile;
				}
				// Texturen in derselben Reihenfolge wie die Polygone sammeln.
				foreach (var tri in world.Triangles)
				{
					if (ProcessTextureInfoC2(
						8L,
						tri.Texture, tri.Animated,
						world.Textures, world.AnimatedTextures,
						out var info) && info != null)
						GetTile(info, false);
				}
				foreach (var quad in world.Quads)
				{
					if (ProcessTextureInfoC2(
						8L,
						quad.Texture, quad.Animated,
						world.Textures, world.AnimatedTextures,
						out var info) && info != null)
						GetTile(info, true);
				}
				const int columns = 8;
				const int padding = 2;
				tiles.Sort((a, b) =>
				{
					int heightCompare = b.Image.Height.CompareTo(a.Image.Height);
					return heightCompare != 0
						? heightCompare
						: b.Image.Width.CompareTo(a.Image.Width);
				});
				long totalArea = 0;
				int widestTile = 1;
				foreach (var tile in tiles)
				{
					int w = tile.Image.Width + padding * 2;
					int h = tile.Image.Height + padding * 2;
					totalArea += (long)w * h;
					widestTile = Math.Max(widestTile, w);
				}
				int targetWidth = Math.Max(
					widestTile,
					(int)Math.Ceiling(Math.Sqrt(totalArea))
				);
				int cursorX = 0;
				int cursorY = 0;
				int rowHeight = 0;
				int usedWidth = 0;
				foreach (var tile in tiles)
				{
					int packedWidth = tile.Image.Width + padding * 2;
					int packedHeight = tile.Image.Height + padding * 2;
					if (cursorX > 0 && cursorX + packedWidth > targetWidth)
					{
						cursorY += rowHeight;
						cursorX = 0;
						rowHeight = 0;
					}
					tile.AtlasX = cursorX + padding;
					tile.AtlasY = cursorY + padding;
					cursorX += packedWidth;
					rowHeight = Math.Max(rowHeight, packedHeight);
					usedWidth = Math.Max(usedWidth, cursorX);
				}
				int atlasWidth = Math.Max(1, usedWidth);
				int atlasHeight = Math.Max(1, cursorY + rowHeight);
				string basename = $"scenery_{worldNumber:D3}";
				string atlasName = basename + "_uv_atlas.png";
				using (Bitmap atlas = new Bitmap(
					atlasWidth, atlasHeight,
					System.Drawing.Imaging.PixelFormat.Format32bppArgb))
				{
					using (Graphics graphics = Graphics.FromImage(atlas))
					{
						graphics.Clear(Color.Transparent);
						foreach (var tile in tiles)
						{
							graphics.DrawImageUnscaled(
								tile.Image,
								tile.AtlasX,
								tile.AtlasY
							);
						}
					}
					atlas.Save(
						Path.Combine(outputFolder, atlasName),
						ImageFormat.Png
					);
				}
			int animatedTriangles = world.Triangles.Count(t => t.Animated);
			int animatedQuads = world.Quads.Count(q => q.Animated);
			int missingTextures = 0;
			int untexturedPolygons = 0;
			foreach (var tri in world.Triangles)
			{
				bool ok = ProcessTextureInfoC2(
					8L,
					tri.Texture, tri.Animated,
					world.Textures, world.AnimatedTextures,
					out var info);
				if (!ok)
					missingTextures++;
				else if (info == null)
					untexturedPolygons++;
			}
			foreach (var quad in world.Quads)
			{
				bool ok = ProcessTextureInfoC2(
					8L,
					quad.Texture, quad.Animated,
					world.Textures, world.AnimatedTextures,
					out var info);
				if (!ok)
					missingTextures++;
				else if (info == null)
					untexturedPolygons++;
			}
			Console.WriteLine(
				$"Scenery {worldNumber}: " +
				$"Animated Tris={animatedTriangles}, " +
				$"Animated Quads={animatedQuads}, " +
				$"Failed Textures={missingTextures}, " +
				$"Untextured={untexturedPolygons}");
				var obj = new StringBuilder();
				obj.AppendLine($"mtllib {basename}_uv.mtl");
				obj.AppendLine($"o {basename}");
				obj.AppendLine("usemtl scenery_texture");
				int nextIndex = 1;
				void AddFace(
					int[] vertexIndices,
					ModelTexture? info,
					bool isQuad,
					int[] uvCorners)
				{
					SceneryAtlasTile? tile =
						info != null ? GetTile(info, isQuad) : null;
					foreach (int index in vertexIndices)
					{
						if (index < 0 || index >= world.Vertices.Count)
							return;
					}
					int startIndex = nextIndex;
					foreach (int index in vertexIndices)
					{
						SceneryVertex vert = world.Vertices[index];
						SceneryColor color = world.Colors[vert.Color];
						Vector3 pos =
							(new Vector3(vert.X, vert.Y, vert.Z) * 16 +
							new Vector3(world.XOffset, world.YOffset, world.ZOffset))
							/ GameScales.WorldC1;
						obj.AppendLine(string.Format(
							CultureInfo.InvariantCulture,
							"v {0:R} {1:R} {2:R} {3:F6} {4:F6} {5:F6}",
							pos.X, pos.Y, pos.Z,
							color.Red / 255f,
							color.Green / 255f,
							color.Blue / 255f
						));
					}
					foreach (int corner in uvCorners)
					{
						float u = 0;
						float v = 0;
						if (tile != null && info != null)
						{
							int tx = corner switch
							{
								1 => (int)info.X1,
								2 => (int)info.X2,
								3 => (int)info.X3,
								4 => (int)info.X4,
								_ => 0
							};
							int ty = corner switch
							{
								1 => (int)info.Y1,
								2 => (int)info.Y2,
								3 => (int)info.Y3,
								4 => (int)info.Y4,
								_ => 0
							};
							u = (tile.AtlasX + tx - tile.Left) /
								(float)atlasWidth;
							v = 1f - (tile.AtlasY + ty - tile.Top) /
								(float)atlasHeight;
						}
						obj.AppendLine(string.Format(
							CultureInfo.InvariantCulture,
							"vt {0:R} {1:R}", u, v));
					}
					obj.Append("f");
					for (int i = 0; i < vertexIndices.Length; i++)
					{
						int index = startIndex + i;
						obj.Append($" {index}/{index}");
					}
					obj.AppendLine();
					nextIndex += vertexIndices.Length;
				}
				foreach (var tri in world.Triangles)
				{
					ModelTexture? info = null;
					if (!ProcessTextureInfoC2(
						8L,
						tri.Texture, tri.Animated,
						world.Textures, world.AnimatedTextures,
						out info))
						continue;
					AddFace(
						new[] { tri.VertexA, tri.VertexB, tri.VertexC },
						info, false, new[] { 2, 1, 3 });
				}
				foreach (var quad in world.Quads)
				{
					ModelTexture? info = null;
					if (!ProcessTextureInfoC2(
						8L,
						quad.Texture, quad.Animated,
						world.Textures, world.AnimatedTextures,
						out info))
						continue;
					AddFace(
						new[] { quad.VertexA, quad.VertexB, quad.VertexC },
						info, true, new[] { 2, 1, 3 });
					AddFace(
						new[] { quad.VertexA, quad.VertexD, quad.VertexC },
						info, true, new[] { 2, 4, 3 });
				}
				File.WriteAllText(
					Path.Combine(outputFolder, basename + "_uv.obj"),
					obj.ToString());
				File.WriteAllText(
					Path.Combine(outputFolder, basename + "_uv.mtl"),
					$"newmtl scenery_texture\n" +
					$"Kd 1.0 1.0 1.0\n" +
					$"map_Kd {atlasName}\n");
				foreach (var tile in tiles)
					tile.Image.Dispose();
				File.AppendAllText(
					@"D:\CrashMeshes\scenery_debug.txt",
					$"Scenery {worldNumber}: " +
					$"Animated Tris={animatedTriangles}, " +
					$"Animated Quads={animatedQuads}, " +
					$"Failed Textures={missingTextures}, " +
					$"Untextured={untexturedPolygons}\n"
				);
				var animatedModes = new Dictionary<string, int>();
				void CountAnimatedTexture(
					ModelTexture? info,
					bool animated)
				{
					if (!animated || info == null)
						return;
					string key =
						$"Mode={info.ColorMode}, Blend={info.BlendMode}";
					if (!animatedModes.ContainsKey(key))
						animatedModes[key] = 0;
					animatedModes[key]++;
				}
				foreach (var tri in world.Triangles)
				{
					if (ProcessTextureInfoC2(
						8L,
						tri.Texture, tri.Animated,
						world.Textures, world.AnimatedTextures,
						out var info))
					{
						CountAnimatedTexture(info, tri.Animated);
					}
				}
				foreach (var quad in world.Quads)
				{
					if (ProcessTextureInfoC2(
						8L,
						quad.Texture, quad.Animated,
						world.Textures, world.AnimatedTextures,
						out var info))
					{
						CountAnimatedTexture(info, quad.Animated);
					}
				}
				foreach (var pair in animatedModes.OrderBy(x => x.Key))
				{
					File.AppendAllText(
						@"D:\CrashMeshes\scenery_debug.txt",
						$"Animated: {pair.Key}, Count={pair.Value}\n"
					);
				}
				worldNumber++;

			}
		}


        private void RenderTriangle(SceneryEntry world, int index)
        {
            var tri = world.Triangles[index];
            if (tri.VertexA >= world.Vertices.Count || tri.VertexB >= world.Vertices.Count || tri.VertexC >= world.Vertices.Count)
                return;
            if (!ProcessTextureInfoC2(8L,tri.Texture, tri.Animated, world.Textures, world.AnimatedTextures, out var polygon_texture_info))
                return;
            ref var a = ref _vao.Verts[_vao.CurVert + 0];
            ref var b = ref _vao.Verts[_vao.CurVert + 1];
            ref var c = ref _vao.Verts[_vao.CurVert + 2];
            VertexTexInfo tex = new(); // completely untextured
            if (polygon_texture_info != null)
            {
                var info = polygon_texture_info;
                tex = new(tpages[world.GetTPAG(info.Page)], color: info.ColorMode, blend: info.BlendMode, clutx: info.ClutX, cluty: info.ClutY);
                a.st = new(info.X2, info.Y2);
                b.st = new(info.X1, info.Y1);
                c.st = new(info.X3, info.Y3);

                _vao.BlendModes |= VertexTexInfo.GetBlendMode(info.BlendMode);
            }
            a.tex = tex;
            b.tex = tex;
            c.tex = tex;

            RenderVertex(world, tri.VertexA);
            RenderVertex(world, tri.VertexB);
            RenderVertex(world, tri.VertexC);
        }

        private void RenderQuad(SceneryEntry world, int index, int state)
        {
            var quad = world.Quads[index];
            if (quad.VertexA >= world.Vertices.Count || quad.VertexB >= world.Vertices.Count || quad.VertexC >= world.Vertices.Count || quad.VertexD >= world.Vertices.Count)
                return;
            if (!ProcessTextureInfoC2(quad.Texture, quad.Animated, world.Textures, world.AnimatedTextures, out var polygon_texture_info))
                return;
            ref var a = ref _vao.Verts[_vao.CurVert + 0];
            ref var b = ref _vao.Verts[_vao.CurVert + 1];
            ref var c = ref _vao.Verts[_vao.CurVert + 2];
            ref var d = ref _vao.Verts[_vao.CurVert + 3];
            ref var e = ref _vao.Verts[_vao.CurVert + 4];
            ref var f = ref _vao.Verts[_vao.CurVert + 5];
            VertexTexInfo tex = new(); // completely untextured
            if (polygon_texture_info != null)
            {
                var info = polygon_texture_info;
                tex = new(tpages[world.GetTPAG(info.Page)], color: info.ColorMode, blend: info.BlendMode, clutx: info.ClutX, cluty: info.ClutY);
                a.st = new(info.X2, info.Y2);
                b.st = new(info.X1, info.Y1);
                c.st = new(info.X3, info.Y3);
                d.st = new(info.X2, info.Y2);
                e.st = new(info.X4, info.Y4);
                f.st = new(info.X3, info.Y3);

                _vao.BlendModes |= VertexTexInfo.GetBlendMode(info.BlendMode);
            }
            a.tex = tex;
            b.tex = tex;
            c.tex = tex;
            d.tex = tex;
            e.tex = tex;
            f.tex = tex;

            if (state == 1)
            {
                RenderVertex(world, quad.VertexA);
                RenderVertex(world, quad.VertexB);
                RenderVertex(world, quad.VertexC);
            }
            else if (state == 2)
            {
                b = d;
                RenderVertex(world, quad.VertexA);
                RenderVertex(world, quad.VertexD);
                RenderVertex(world, quad.VertexC);
            }
            else if (state == 3)
            {
                RenderVertex(world, quad.VertexA);
                RenderVertex(world, quad.VertexB);
                RenderVertex(world, quad.VertexC);
                _vao.CopyAttrib(_vao.CurVert - 3); // copy A
                RenderVertex(world, quad.VertexD);
                _vao.CopyAttrib(_vao.CurVert - 3); // copy C
            }
        }

		private static int DecodeSceneryPixel(
			byte[] data,
			int u,
			int v,
			int mode,
			int clutX,
			int clutY,
			int blendMode)
		{
			short raw;
			if (mode == 0)
			{
				int index = data[u / 2 + v * 512];
				index = (u & 1) == 0 ? index & 15 : index >> 4;
				raw = BitConv.FromInt16(data,
					clutY * 512 + (clutX * 16 + index) * 2);
			}
			else if (mode == 1)
			{
				int index = data[u + v * 512];
				raw = BitConv.FromInt16(data,
					clutY * 512 + (clutX * 16 + index) * 2);
			}
			else
			{
				raw = BitConv.FromInt16(data, u * 2 + v * 512);
			}
			return PixelConv.Convert5551_8888(raw, blendMode);
		}

		private sealed class SceneryAtlasTile
		{
			public string Key = "";
			public Bitmap Image = null!;
			public int Left;
			public int Top;
			public int AtlasX;
			public int AtlasY;
		}

		public void ExportSceneryAtlas(string outputFolder)
		{
			Directory.CreateDirectory(outputFolder);
			int worldNumber = 0;
			foreach (var world in GetWorlds())
			{
				if (world == null || world.IsSky)
					continue;
				var tiles = new List<Bitmap>();
				var seen = new HashSet<string>();
				void AddTexture(ModelTexture info, bool isQuad)
				{
					int pageId = world.GetTPAG(info.Page);
					var chunk = nsf.GetEntry<TextureChunk>(pageId);
					if (chunk == null)
						return;
					int mode = info.ColorMode;
					if (mode < 0 || mode > 2)
						return;
					int left = Math.Min((int)info.X1,
						Math.Min((int)info.X2, (int)info.X3));
					int right = Math.Max((int)info.X1,
						Math.Max((int)info.X2, (int)info.X3));
					int top = Math.Min((int)info.Y1,
						Math.Min((int)info.Y2, (int)info.Y3));
					int bottom = Math.Max((int)info.Y1,
						Math.Max((int)info.Y2, (int)info.Y3));
					if (isQuad)
					{
						left = Math.Min(left, (int)info.X4);
						right = Math.Max(right, (int)info.X4);
						top = Math.Min(top, (int)info.Y4);
						bottom = Math.Max(bottom, (int)info.Y4);
					}
					int pageWidth = 256 << (2 - mode);
					left = Math.Clamp(left, 0, pageWidth);
					right = Math.Clamp(right, 0, pageWidth);
					top = Math.Clamp(top, 0, 128);
					bottom = Math.Clamp(bottom, 0, 128);
					int width = right - left;
					int height = bottom - top;
					if (width <= 0 || height <= 0)
						return;
					string key =
						$"{pageId}_{mode}_{info.ClutX}_{info.ClutY}_" +
						$"{info.BlendMode}_{left}_{top}_{width}_{height}";
					if (!seen.Add(key))
						return;
					Bitmap tile = new Bitmap(
						width,
						height,
						System.Drawing.Imaging.PixelFormat.Format32bppArgb
					);
					for (int y = 0; y < height; y++)
					{
						for (int x = 0; x < width; x++)
						{
							int pixel = DecodeSceneryPixel(
								chunk.Data,
								left + x,
								top + y,
								mode,
								info.ClutX,
								info.ClutY,
								info.BlendMode
							);
							tile.SetPixel(x, y, Color.FromArgb(pixel));
						}
					}
					tiles.Add(tile);
				}
				foreach (var tri in world.Triangles)
				{
					if (ProcessTextureInfoC2(
						tri.Texture,
						tri.Animated,
						world.Textures,
						world.AnimatedTextures,
						out var info) && info != null)
					{
						AddTexture(info, false);
					}
				}
				foreach (var quad in world.Quads)
				{
					if (ProcessTextureInfoC2(
						quad.Texture,
						quad.Animated,
						world.Textures,
						world.AnimatedTextures,
						out var info) && info != null)
					{
						AddTexture(info, true);
					}
				}
				if (tiles.Count == 0)
				{
					worldNumber++;
					continue;
				}
				// Einfaches Raster mit maximal 8 Spalten.
				const int columns = 8;
				const int padding = 2;
				int cellWidth = tiles.Max(t => t.Width) + padding * 2;
				int cellHeight = tiles.Max(t => t.Height) + padding * 2;
				int usedColumns = Math.Min(columns, tiles.Count);
				int rows = (tiles.Count + columns - 1) / columns;
				using Bitmap atlas = new Bitmap(
					usedColumns * cellWidth,
					rows * cellHeight,
					System.Drawing.Imaging.PixelFormat.Format32bppArgb
				);
				using (Graphics graphics = Graphics.FromImage(atlas))
				{
					graphics.Clear(Color.Transparent);
					for (int i = 0; i < tiles.Count; i++)
					{
						int x = (i % columns) * cellWidth + padding;
						int y = (i / columns) * cellHeight + padding;
						graphics.DrawImageUnscaled(tiles[i], x, y);
					}
				}
				string filename = Path.Combine(
					outputFolder,
					$"scenery_{worldNumber:D3}_atlas.png"
				);
				atlas.Save(filename, ImageFormat.Png);
				foreach (Bitmap tile in tiles)
					tile.Dispose();
				Console.WriteLine(
					$"Atlas: {filename} | Texturen: {tiles.Count}"
				);
				worldNumber++;
			}
		}


		public void ExportSceneryPLY(string outputFolder)
		{
			Directory.CreateDirectory(outputFolder);
			int worldNumber = 0;
			foreach (var world in GetWorlds())
			{
				if (world == null)
					continue;
				// Sky verwendet einen kameraabhängigen Offset.
				if (world.IsSky)
					continue;
				var vertices = new List<string>();
				var faces = new List<string>();
				Vector3 offset = new Vector3(
					world.XOffset,
					world.YOffset,
					world.ZOffset
				);
				void AddTriangle(int ia, int ib, int ic)
				{
					if (ia < 0 || ib < 0 || ic < 0 ||
						ia >= world.Vertices.Count ||
						ib >= world.Vertices.Count ||
						ic >= world.Vertices.Count)
						return;
					int[] indices = { ia, ib, ic };
					// Jede Dreiecksecke bekommt ihren eigenen Vertex.
					// Dadurch bleiben die Farben eindeutig zugeordnet.
					int first = vertices.Count;
					foreach (int index in indices)
					{
						SceneryVertex vert = world.Vertices[index];
						if (vert.Color < 0 || vert.Color >= world.Colors.Count)
							return;
						SceneryColor color = world.Colors[vert.Color];
						Vector3 pos =
							(new Vector3(vert.X, vert.Y, vert.Z) * 16 + offset)
							/ GameScales.WorldC1;
						vertices.Add(string.Format(
							CultureInfo.InvariantCulture,
							"{0:R} {1:R} {2:R} {3} {4} {5}",
							pos.X, pos.Y, pos.Z,
							color.Red, color.Green, color.Blue
						));
					}
					faces.Add($"3 {first} {first + 1} {first + 2}");
				}
				foreach (var tri in world.Triangles)
				{
					AddTriangle(
						tri.VertexA,
						tri.VertexB,
						tri.VertexC
					);
				}
				foreach (var quad in world.Quads)
				{
					// Entspricht RenderQuad(world, index, 3).
					AddTriangle(
						quad.VertexA,
						quad.VertexB,
						quad.VertexC
					);
					AddTriangle(
						quad.VertexA,
						quad.VertexD,
						quad.VertexC
					);
				}
				var sb = new StringBuilder();
				sb.AppendLine("ply");
				sb.AppendLine("format ascii 1.0");
				sb.AppendLine("comment Exported by CBEditTextureCloner");
				sb.AppendLine($"element vertex {vertices.Count}");
				sb.AppendLine("property float x");
				sb.AppendLine("property float y");
				sb.AppendLine("property float z");
				sb.AppendLine("property uchar red");
				sb.AppendLine("property uchar green");
				sb.AppendLine("property uchar blue");
				sb.AppendLine($"element face {faces.Count}");
				sb.AppendLine("property list uchar int vertex_indices");
				sb.AppendLine("end_header");
				foreach (string vertex in vertices)
					sb.AppendLine(vertex);
				foreach (string face in faces)
					sb.AppendLine(face);
				string filename = Path.Combine(
					outputFolder,
					$"scenery_{worldNumber:D3}.ply"
				);
				File.WriteAllText(filename, sb.ToString());
				Console.WriteLine(
					$"PLY Export: {filename} | " +
					$"Vertices={vertices.Count}, Faces={faces.Count}"
				);
				worldNumber++;
			}
		}


		private void ExportTexture(
			SceneryEntry world,
			ModelTexture info,
			bool isQuad,
			string folder,
			HashSet<string> seen,
			ref int exported)
		{
			int pageId = world.GetTPAG(info.Page);
			var chunk = nsf.GetEntry<TextureChunk>(pageId);
			if (chunk == null)
				return;
			int mode = info.ColorMode;
			if (mode > 2)
				return;
			int x1 = (int)info.X1;
			int x2 = (int)info.X2;
			int x3 = (int)info.X3;
			int x4 = (int)info.X4;
			int y1 = (int)info.Y1;
			int y2 = (int)info.Y2;
			int y3 = (int)info.Y3;
			int y4 = (int)info.Y4;
			int left = Math.Min(x1, Math.Min(x2, x3));
			int right = Math.Max(x1, Math.Max(x2, x3));
			int top = Math.Min(y1, Math.Min(y2, y3));
			int bottom = Math.Max(y1, Math.Max(y2, y3));
			if (isQuad)
			{
				left = Math.Min(left, x4);
				right = Math.Max(right, x4);
				top = Math.Min(top, y4);
				bottom = Math.Max(bottom, y4);
			}
			int pageWidth = 256 << (2 - mode);
			left = Math.Clamp(left, 0, pageWidth);
			right = Math.Clamp(right, 0, pageWidth);
			top = Math.Clamp(top, 0, 128);
			bottom = Math.Clamp(bottom, 0, 128);
			int width = right - left;
			int height = bottom - top;
			if (width <= 0 || height <= 0)
				return;
			string key = $"{pageId}_{mode}_{info.ClutX}_{info.ClutY}_{info.BlendMode}_{left}_{top}_{width}_{height}";
			if (!seen.Add(key))
				return;
			using Bitmap bitmap = new Bitmap(width, height, System.Drawing.Imaging.PixelFormat.Format32bppArgb);
			for (int y = 0; y < height; y++)
			{
				for (int x = 0; x < width; x++)
				{
					int u = left + x;
					int v = top + y;
					int pixel = DecodeSceneryPixel(chunk.Data, u, v, mode,
						info.ClutX, info.ClutY, info.BlendMode);
					bitmap.SetPixel(x, y, Color.FromArgb(pixel));
				}
			}
			string filename = $"texture_{exported:D4}_page_{pageId}_mode_{mode}.png";
			bitmap.Save(Path.Combine(folder, filename), ImageFormat.Png);
			exported++;
		}

		private void RenderVertex(SceneryEntry world, int index)
		{
			SceneryVertex vert = world.Vertices[index];
			SceneryColor color = world.Colors[vert.Color];
			_vao.Verts[_vao.CurVert].trans =
				(new Vector3(vert.X, vert.Y, vert.Z) * 16 + world_offset)
				/ GameScales.WorldC1;
			_vao.Verts[_vao.CurVert].rgba =
				new(color.Red, color.Green, color.Blue, 255);
			_vao.CurVert++;
		}

		public void ExportSceneryTextures(string outputFolder)
		{
			Directory.CreateDirectory(outputFolder);
			string logFile = Path.Combine(outputFolder, "debug.txt");
			File.AppendAllText(logFile,
				"\n=== SCENERY EXPORT START ===\n");
			int worldCount = 0;
			int exported = 0;
			HashSet<string> seen = new();
			foreach (var world in GetWorlds())
			{
				worldCount++;
				if (world == null)
				{
					File.AppendAllText(logFile, "World = NULL\n");
					continue;
				}
				File.AppendAllText(logFile,
					$"World {worldCount}: " +
					$"Triangles={world.Triangles.Count}, " +
					$"Quads={world.Quads.Count}, " +
					$"Textures={world.Textures.Count}\n");
				foreach (var tri in world.Triangles)
				{
					if (ProcessTextureInfoC2(
						8L,
						tri.Texture,
						tri.Animated,
						world.Textures,
						world.AnimatedTextures,
						out var info) && info != null)
					{
						ExportTexture(world, info, false,
							outputFolder, seen, ref exported);
					}
				}
				foreach (var quad in world.Quads)
				{
					if (ProcessTextureInfoC2(
						8L,
						quad.Texture,
						quad.Animated,
						world.Textures,
						world.AnimatedTextures,
						out var info) && info != null)
					{
						ExportTexture(world, info, true,
							outputFolder, seen, ref exported);
					}
				}
			}
			File.AppendAllText(logFile,
				$"Worlds insgesamt: {worldCount}\n" +
				$"Exportierte Texturen: {exported}\n" +
				"=== SCENERY EXPORT ENDE ===\n");
			Console.WriteLine(
				$"Exported {exported} scenery textures to {outputFolder}");
		}
    }
}