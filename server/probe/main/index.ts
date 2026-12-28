// @ts-nocheck
// 시험 기계에서만 씀: 실행기의 첫 함수. /<이름> 으로 온 요청을 그 이름의 함수(사용자 실행기)로 한 번 넘김
Deno.serve(async (req) => {
  const name = new URL(req.url).pathname.split('/')[1];
  if (name === 'health') return new Response('ok');
  if (!/^[a-z-]+$/.test(name)) return new Response('no', { status: 404 });
  try {
    const worker = await EdgeRuntime.userWorkers.create({
      servicePath: '/home/deno/functions/' + name,
      memoryLimitMb: 150,
      workerTimeoutMs: 60000,
      noModuleCache: false,
      envVars: [],
    });
    return await worker.fetch(req);
  } catch (e) {
    return Response.json({ err: String(e).slice(0, 300) }, { status: 500 });
  }
});
