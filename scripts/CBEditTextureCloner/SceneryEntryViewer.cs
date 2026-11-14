using CrashEdit.Crash;
using OpenTK.Graphics.OpenGL4;
using OpenTK.Mathematics;
using System.Drawing;
using System.Drawing.Imaging;

namespace CrashEdit.CE
{
    public class SceneryEntryViewer : BaseSceneryEntryViewer<SceneryEntry>
    {
		private List<SLSTPolygonID>? sortlist;
		public SceneryEntryViewer(NSF nsf, int world) : base(nsf, world)
		{
			ExportSceneryTextures(@"D:\CrashTextures");
		}
		public SceneryEntryViewer(NSF nsf, IEnumerable<int> worlds) : base(nsf, worlds)
		{
			ExportSceneryTextures(@"D:\CrashTextures");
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

        private void RenderTriangle(SceneryEntry world, int index)
        {
            var tri = world.Triangles[index];
            if (tri.VertexA >= world.Vertices.Count || tri.VertexB >= world.Vertices.Count || tri.VertexC >= world.Vertices.Count)
                return;
            if (!ProcessTextureInfoC2(tri.Texture, tri.Animated, world.Textures, world.AnimatedTextures, out var polygon_texture_info))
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