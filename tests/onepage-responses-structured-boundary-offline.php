<?php
declare(strict_types=1);

require_once dirname(__DIR__).'/src/Integration/OnepageCopyProcessWorker.php';
require_once dirname(__DIR__).'/src/Integration/OnepageResponsesStructuredBoundary.php';

use Imagine\Agents\Integration\OnepageCopyProcessWorker as Worker;
use Imagine\Agents\Integration\OnepageResponsesStructuredBoundary as Boundary;

$checks = 0;
$ok = static function (bool $condition, string $name) use (&$checks): void {
    if (!$condition) throw new RuntimeException('OnePage Responses candidate: '.$name);
    ++$checks;
};
$deny = static function (callable $call, string $name) use ($ok): void {
    try {
        $call();
    } catch (RuntimeException $e) {
        $ok($e->getMessage() === 'ONEPAGE_RESPONSES_BOUNDARY_DENIED' &&
            $e->getPrevious() === null, $name);
        return;
    }
    throw new RuntimeException('Candidate incorrectly accepted: '.$name);
};
$json = static fn(mixed $data): string => json_encode(
    $data, JSON_THROW_ON_ERROR | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES,
);
$task = [
    'schemaVersion'=>'sites.onepage-agent-task.v1',
    'taskRef'=>'task-'.str_repeat('a',32),
    'correlationRef'=>'corr-'.str_repeat('b',32),
    'agentVersion'=>Worker::VERSION,
    'briefRevision'=>1,
    'briefSha256'=>str_repeat('c',64),
    'copyHints'=>[
        'subject'=>'Serviços demonstrativos de manutenção de bicicletas',
        'audience'=>'Público inteiramente fictício',
        'tone'=>'Clareza e acessibilidade',
    ],
];
$taskJson = $json($task);
$model = 'model-fixture-only'; // An inert string, NEVER an authorized production model.
$request = Boundary::request($taskJson, $model);
$req = json_decode($request, true, 16, JSON_THROW_ON_ERROR);
$ok(array_keys($req) === ['model','store','stream','max_output_tokens','input','text'],
    'closed request with no tools, web search, keys or publication commands');
$ok($req['store'] === false && $req['stream'] === false &&
    $req['max_output_tokens'] === 700, 'no storage/stream and bounded output');
$fmt = $req['text']['format'];
$ok($fmt['type'] === 'json_schema' && $fmt['strict'] === true &&
    $fmt['name'] === 'imagine_sites_ai_copy_v1', 'Responses strict structured output');
$schema = $fmt['schema'];
$ok($schema['additionalProperties'] === false &&
    array_keys($schema['properties']) === [
        'schemaVersion', 'headline', 'description', 'callToAction', 'benefits',
    ] && $schema['required'] === array_keys($schema['properties']),
    'only exact Sites v1 fields: no v4, no HTML output');
$ok(str_contains($request, 'TOTALMENTE FICTÍCIA') &&
    !str_contains($request, 'api.openai.com') &&
    !str_contains($request, $task['taskRef']) &&
    !str_contains($request, $task['briefSha256']),
    'copy-only fake prompt: no task identities, endpoint or private briefing');
$ok(strlen($request) < 4096 && $json($req) === $request,
    'bounded canonical API request, deterministic on identical fixture');
$ok(Boundary::request($taskJson,$model) === $request, 'repeat is pure, no API call');

$copy = [
    'schemaVersion'=>'sites.ai-copy.v1',
    'headline'=>'Bicicletas fictícias em boas mãos',
    'description'=>'Uma demonstração de manutenção sem atendimento ou comércio real.',
    'callToAction'=>'Veja o exemplo',
    'benefits'=>['Revisão fictícia','Apoio demonstrativo'],
];
$response = [
    'id'=>'resp_'.str_repeat('d',24),
    'model'=>$model,
    'status'=>'completed',
    'error'=>null,
    'incomplete_details'=>null,
    'output'=>[[
        'type'=>'message',
        'role'=>'assistant',
        'status'=>'completed',
        'content'=>[[
            'type'=>'output_text',
            'text'=>$json($copy),
            'annotations'=>[],
        ]],
    ]],
    'usage'=>['input_tokens'=>112,'output_tokens'=>84,'total_tokens'=>196],
];
$accepted = Boundary::accept($taskJson,$json($response),$model);
$ok($accepted['executionMode'] === 'recorded-provider-response-only',
    'candidate never claims a real provider call');
$ok($accepted['providerResponseRef'] === $response['id'] &&
    $accepted['providerModel'] === $model,
    'non-secret response ref and explicit fixture model');
$ok($accepted['agentVersion'] === Worker::VERSION &&
    $accepted['taskRef'] === $task['taskRef'] &&
    $accepted['correlationRef'] === $task['correlationRef'],
    'provider evidence does not lose synthetic worker version or task correlation');
$ok($accepted['briefRevision'] === 1 &&
    $accepted['briefSha256'] === $task['briefSha256'] &&
    $accepted['taskSha256'] === hash('sha256',$taskJson),
    'provenance remains tied to exact synthetic task and briefing revision');
$ok($accepted['acceptedCopyJson'] === $json($copy) &&
    $accepted['acceptedCopySha256'] === hash('sha256',$json($copy)),
    'accepted v1 copy bytes and digest preserved');
$ok($accepted['inputTokens'] === 112 && $accepted['outputTokens'] === 84,
    'usage recorded from fake response, never inferred');
$ok(!isset($accepted['canPublish'],$accepted['clientAccepted']),
    'provider has no approval/publication authority');

$mutTask = $task; $mutTask['copyHints']['subject']='Dados reais de comprador';
$deny(static fn()=>Boundary::request($json($mutTask),$model),
    'deny real customer task without access to provider');
$deny(static fn()=>Boundary::request($taskJson,''),
    'no implicit model selection');
$deny(static fn()=>Boundary::request($taskJson,'model with space'),
    'reject invalid untrusted model argument');
$deny(static fn()=>Boundary::accept($taskJson,'{',$model),
    'reject malformed API envelope');
$deny(static fn()=>Boundary::accept($taskJson,$json($response),'different-model'),
    'reject wrong model even if envelope is otherwise successful');
$mut=$response; $mut['status']='incomplete';
$deny(static fn()=>Boundary::accept($taskJson,$json($mut),$model),
    'reject incomplete response');
$mut=$response; $mut['error']=['message'=>'fake'];
$deny(static fn()=>Boundary::accept($taskJson,$json($mut),$model),
    'reject provider errors');
$mut=$response; $mut['output'][]=$mut['output'][0];
$deny(static fn()=>Boundary::accept($taskJson,$json($mut),$model),
    'reject multiple messages');
$mut=$response; $mut['output'][0]['content'][0]=[
    'type'=>'refusal', 'refusal'=>'no content',
];
$deny(static fn()=>Boundary::accept($taskJson,$json($mut),$model),
    'reject model refusal instead of content');
$mut=$response; $mut['output'][0]['content'][0]['annotations']=[['type'=>'marker']];
$deny(static fn()=>Boundary::accept($taskJson,$json($mut),$model),
    'reject extra annotations');
$mut=$response; $mut['usage']['total_tokens']=195;
$deny(static fn()=>Boundary::accept($taskJson,$json($mut),$model),
    'reject inconsistent provider usage');
$mut=$response; $mut['usage']['input_tokens']='112';
$deny(static fn()=>Boundary::accept($taskJson,$json($mut),$model),
    'reject usage strings');
$mut=$response; $mut['id']='nonsafe-identifier';
$deny(static fn()=>Boundary::accept($taskJson,$json($mut),$model),
    'reject invalid provider reference');

$badCopy=$copy; $badCopy['published']=true;
$mut=$response; $mut['output'][0]['content'][0]['text']=$json($badCopy);
$deny(static fn()=>Boundary::accept($taskJson,$json($mut),$model),
    'reject model-invented publication flag');
$badCopy=$copy; $badCopy['schemaVersion']='sites.ai-copy.v4';
$mut=$response; $mut['output'][0]['content'][0]['text']=$json($badCopy);
$deny(static fn()=>Boundary::accept($taskJson,$json($mut),$model),
    'reject historical v4');
$badCopy=$copy; $badCopy['headline']='<script>alert(1)</script>';
$mut=$response; $mut['output'][0]['content'][0]['text']=$json($badCopy);
$deny(static fn()=>Boundary::accept($taskJson,$json($mut),$model),
    'reject HTML from model');
$badCopy=$copy; $badCopy['headline']="Compra\u{202E}hoje";
$mut=$response; $mut['output'][0]['content'][0]['text']=$json($badCopy);
$deny(static fn()=>Boundary::accept($taskJson,$json($mut),$model),
    'reject bidi controls');
$badCopy=$copy; $badCopy['benefits']=['a','b','c','d','e'];
$mut=$response; $mut['output'][0]['content'][0]['text']=$json($badCopy);
$deny(static fn()=>Boundary::accept($taskJson,$json($mut),$model),
    'reject oversized benefits list');
$mut=$response; $mut['output'][0]['content'][0]['text']='{"schemaVersion":"sites.ai-copy.v1","headline":"a","headline":"b"}';
$deny(static fn()=>Boundary::accept($taskJson,$json($mut),$model),
    'reject ambiguous duplicate-key JSON');
$mut=$response; $mut['output'][0]['content'][0]['text']=' '.$json($copy);
$ok(Boundary::accept($taskJson,$json($mut),$model)['acceptedCopyJson'] === $json($copy),
    'accept JSON whitespace and normalize after validation');
$mut=$response; $mut['output'][0]['content'][0]['text']=str_repeat('x',4097);
$deny(static fn()=>Boundary::accept($taskJson,$json($mut),$model),
    'reject oversized model output');
$mut=$response; $mut['output'][0]['content'][0]['text']=$json($copy);
$mut['output'][0]['content'][]=['type'=>'output_text','text'=>$json($copy)];
$deny(static fn()=>Boundary::accept($taskJson,$json($mut),$model),
    'reject multi-part model copy');

// Real API wire shapes: formatting, empty logprobs, auxiliary reasoning and
// usage detail subsets must not turn a valid completed answer into a failure.
$mut=$response;
$mut['object']='response'; $mut['tools']=[];
$mut['output'][0]['id']='msg_'.str_repeat('e',24);
$mut['output'][0]['phase']='final_answer';
$mut['output'][0]['content'][0]['logprobs']=[];
$mut['output'][0]['content'][0]['text']=json_encode(
    array_reverse($copy,true), JSON_THROW_ON_ERROR | JSON_PRETTY_PRINT,
);
$mut['usage']['input_tokens_details']=['cached_tokens'=>32,'cache_write_tokens'=>0];
$mut['usage']['output_tokens_details']=['reasoning_tokens'=>40];
$reasoning=[
    'id'=>'rs_'.str_repeat('f',24), 'type'=>'reasoning', 'summary'=>[],
    'encrypted_content'=>'opaque-fixture-only',
];
array_unshift($mut['output'],$reasoning);
$formatted=Boundary::accept($taskJson,json_encode($mut,JSON_THROW_ON_ERROR|JSON_PRETTY_PRINT),$model);
$ok($formatted['acceptedCopyJson'] === $json($copy) &&
    $formatted['acceptedCopySha256'] === hash('sha256',$json($copy)),
    'canonical copy after escaped Unicode, whitespace and reordered object keys');
$ok($formatted['inputTokens'] === 112 && $formatted['outputTokens'] === 84 &&
    !str_contains($json($formatted),'opaque-fixture-only'),
    'reasoning discarded and token subsets never added twice');
$mut['output'][0]['summary']=[['type'=>'summary_text','text'=>'Auxiliary fixture.']];
$mut['output'][0]['content']=[['type'=>'reasoning_text','text'=>'Opaque test data only.']];
$mut['output'][0]['status']='completed';
$mut['output'][]=$reasoning;
$ok(Boundary::accept($taskJson,$json($mut),$model)['acceptedCopyJson']===$json($copy),
    'bounded multiple reasoning items remain auxiliary to one answer');
$edge=$response; $edge['usage']=['input_tokens'=>112,'output_tokens'=>700,'total_tokens'=>812];
$ok(Boundary::accept($taskJson,$json($edge),$model)['outputTokens']===700,
    'accept exact 700 token request ceiling');
$escapedCopy=$copy; $escapedCopy['headline']='Demonstração de "bicicleta" / exemplo \\ revisão';
$edge=$response; $edge['output'][0]['content'][0]['text']=json_encode($escapedCopy,JSON_THROW_ON_ERROR);
$ok(Boundary::accept($taskJson,$json($edge),$model)['acceptedCopyJson']===$json($escapedCopy),
    'JSON scanner handles escaped quote, slash, backslash and Unicode correctly');

foreach (['incomplete','in_progress','queued','failed','cancelled'] as $status) {
    $edge=$response; $edge['status']=$status;
    $deny(static fn()=>Boundary::accept($taskJson,$json($edge),$model),'reject '.$status);
}
$edge=$response; unset($edge['output'][0]['status']);
$deny(static fn()=>Boundary::accept($taskJson,$json($edge),$model),'require completed message status');
$edge=$response; $edge['output'][0]['status']='incomplete';
$deny(static fn()=>Boundary::accept($taskJson,$json($edge),$model),'reject incomplete message');
$edge=$response; $edge['output'][0]['phase']='commentary';
$deny(static fn()=>Boundary::accept($taskJson,$json($edge),$model),'reject intermediate commentary');
$edge=$response; $edge['output'][0]['content'][0]['logprobs']=[['token'=>'x']];
$deny(static fn()=>Boundary::accept($taskJson,$json($edge),$model),'reject unexpected logprobs data');
$edge=$response; $edge['output'][]=['type'=>'function_call','name'=>'publish'];
$deny(static fn()=>Boundary::accept($taskJson,$json($edge),$model),'reject tool output alongside copy');
$edge=$response; $edge['tools']=[['type'=>'web_search']];
$deny(static fn()=>Boundary::accept($taskJson,$json($edge),$model),'reject response from tools-enabled request');
$edge=$response; $edge['output'][0]['tool_calls']=[];
$deny(static fn()=>Boundary::accept($taskJson,$json($edge),$model),'reject undeclared message fields');
$edge=$response; $edge['output']=[$reasoning];
$deny(static fn()=>Boundary::accept($taskJson,$json($edge),$model),'reasoning alone is not an answer');
$edge=$response; $edge['output'][]=$reasoning; $edge['output'][1]['status']='in_progress';
$deny(static fn()=>Boundary::accept($taskJson,$json($edge),$model),'reject incomplete reasoning item');
$edge=$response; $edge['output'][]=$reasoning; $edge['output'][1]['summary']=[['type'=>'function_call','text'=>'publish']];
$deny(static fn()=>Boundary::accept($taskJson,$json($edge),$model),'reasoning summary cannot carry a tool item');
$edge=$response; $edge['output'][]=$reasoning; $edge['output'][1]['command']='publish';
$deny(static fn()=>Boundary::accept($taskJson,$json($edge),$model),'reject unknown reasoning fields');
$edge=$response; $edge['output']=array_merge([$response['output'][0]],array_fill(0,5,$reasoning));
$deny(static fn()=>Boundary::accept($taskJson,$json($edge),$model),'bound reasoning item count');
$edge=$response; $edge['usage']=['input_tokens'=>112,'output_tokens'=>701,'total_tokens'=>813];
$deny(static fn()=>Boundary::accept($taskJson,$json($edge),$model),'reject usage beyond request output ceiling');
$edge=$response; $edge['usage']['output_tokens_details']=['reasoning_tokens'=>85];
$deny(static fn()=>Boundary::accept($taskJson,$json($edge),$model),'reasoning subset cannot exceed total output');
$edge=$response; $edge['usage']['input_tokens_details']=['cached_tokens'=>'32'];
$deny(static fn()=>Boundary::accept($taskJson,$json($edge),$model),'reject noninteger cached tokens');
$edge=$response; $edge['incomplete_details']=['reason'=>'max_output_tokens'];
$deny(static fn()=>Boundary::accept($taskJson,$json($edge),$model),'reject conflicting incomplete details');
$edge=$response; $spaceCopy=$copy; $spaceCopy['headline']='   ';
$edge['output'][0]['content'][0]['text']=$json($spaceCopy);
$deny(static fn()=>Boundary::accept($taskJson,$json($edge),$model),'reject blank visible copy');

// json_decode alone keeps the last value; detect even escaped duplicate keys
// in otherwise valid objects at every nesting level, before normalization.
$duplicateEnvelope=substr($json($response),0,-1).',"status":"completed"}';
$deny(static fn()=>Boundary::accept($taskJson,$duplicateEnvelope,$model),'reject top-level duplicate status');
$duplicateEnvelope=str_replace('"output_tokens":84','"output_tokens":10,"output_tokens":84',$json($response));
$deny(static fn()=>Boundary::accept($taskJson,$duplicateEnvelope,$model),'reject nested duplicate usage');
$duplicateEnvelope=str_replace('"status":"completed"','"st\\u0061tus":"failed","status":"completed"',$json($response));
$deny(static fn()=>Boundary::accept($taskJson,$duplicateEnvelope,$model),'reject escaped duplicate keys');
$edge=$response;
$edge['output'][0]['content'][0]['text']=substr($json($copy),0,-1).',"headl\\u0069ne":"segunda versão"}';
$deny(static fn()=>Boundary::accept($taskJson,$json($edge),$model),'reject full valid copy with escaped duplicate headline');
$duplicateEnvelope=substr($json($response),0,-1).',"metadata":{"deep":[{"x":1,"x":2}]}}';
$deny(static fn()=>Boundary::accept($taskJson,$duplicateEnvelope,$model),'reject duplicate inside ignored nested metadata');
$edge=$response; $edge['metadata']=['separate'=>[['x'=>1],['x'=>2]],'empty'=>(object)[]];
$ok(Boundary::accept($taskJson,$json($edge),$model)['acceptedCopyJson']===$json($copy),
    'same key in distinct objects is not a duplicate');

// The persisted response must also fit the existing Sites copy contract.
$edge=$response; $blankCopy=$copy; $blankCopy['headline']="\u{00A0}";
$edge['output'][0]['content'][0]['text']=$json($blankCopy);
$deny(static fn()=>Boundary::accept($taskJson,$json($edge),$model),
    'Unicode-only whitespace rejected before Sites consumption');
$edge=$response; $buttonCopy=$copy; $buttonCopy['callToAction']=str_repeat('á',80);
$edge['output'][0]['content'][0]['text']=$json($buttonCopy);
$ok(Boundary::accept($taskJson,$json($edge),$model)['acceptedCopyJson']===$json($buttonCopy),
    'Sites exact 80-character CTA accepted with multibyte text');
$buttonCopy['callToAction'].='a'; $edge['output'][0]['content'][0]['text']=$json($buttonCopy);
$deny(static fn()=>Boundary::accept($taskJson,$json($edge),$model),
    '81-character CTA refused before a renderer-incompatible result is persisted');
foreach (['http://example.test','HTTPS://example.test','javascript:alert(1)','data:text/plain,demo'] as $url) {
    $edge=$response; $unsafe=$copy; $unsafe['benefits'][0]=$url;
    $edge['output'][0]['content'][0]['text']=$json($unsafe);
    $deny(static fn()=>Boundary::accept($taskJson,$json($edge),$model),
        'Sites prohibited scheme refused in copy: '.$url);
}
$budgetCopy=$copy;
$budgetCopy['headline']=str_repeat('/',180);
$budgetCopy['description']=str_repeat('😀',480);
$budgetCopy['callToAction']=str_repeat('/',80);
$budgetCopy['benefits']=[str_repeat('😀',145),str_repeat('😀',145),str_repeat('😀',145),'a'];
$ok(strlen($json($budgetCopy))<=4096 &&
    strlen(json_encode($budgetCopy,JSON_THROW_ON_ERROR|JSON_UNESCAPED_UNICODE))>4096,
    'fixture isolates the Sites slash-escaped byte budget');
$edge=$response; $edge['output'][0]['content'][0]['text']=$json($budgetCopy);
$deny(static fn()=>Boundary::accept($taskJson,$json($edge),$model),
    'copy fits provider bytes but exceeds Sites encoded budget');

echo 'ONEPAGE RESPONSES STRUCTURED PASS: '.$checks.
    ' offline assertions; RECORDED FIXTURE ONLY; NO API CALL; NO-GO.'."\n";
