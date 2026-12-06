package com.psyagent.controller;

import com.psyagent.dto.ChatRequest;
import com.psyagent.dto.ChatResponse;
import com.psyagent.dto.Caller;
import com.psyagent.dto.SourceItem;
import com.psyagent.service.RagService;
import com.psyagent.service.MemoryService;
import com.psyagent.service.RiskEvaluator;
import com.psyagent.service.ToolCallContext;
import org.springframework.http.MediaType;
import org.springframework.http.codec.ServerSentEvent;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import reactor.core.publisher.Flux;

@RestController
@RequestMapping("/api")
public class ChatController {

    private final RagService ragService;
    private final MemoryService memoryService;
    private final RiskEvaluator riskEvaluator;

    public ChatController(RagService ragService, MemoryService memoryService, RiskEvaluator riskEvaluator) {
        this.ragService = ragService;
        this.memoryService = memoryService;
        this.riskEvaluator = riskEvaluator;
    }

    /**
     * 用户提问 -> 强制风险预检（规则+LLM+BERT三重） -> Agent 自主决策 -> 大模型生成回答。
     * 无论大模型是否主动调用 evaluate_risk_level，每条消息都会先过一次风险检测。
     */
    @PostMapping("/chat")
    public ChatResponse chat(@RequestBody ChatRequest request,
                             @RequestHeader(value = "X-User-Id", required = false) String userId,
                             @RequestHeader(value = "X-User-Name", required = false) String userName,
                             @RequestHeader(value = "X-User-Role", required = false) String userRole) {
        Caller caller = Caller.from(userId, userName, userRole);
        memoryService.recordTurn(caller, "user", request.question(), null);

        // 🛡️ 强制风险预检：每条消息都过三重检测，不依赖大模型是否调用工具
        String emotionCtx = request.emotionContext() instanceof String s ? s : null;
        RiskEvaluator.RiskResult preCheck = riskEvaluator.evaluate(request.question(), emotionCtx);

        ChatResponse response = ragService.answer(request.question(), request.emotionContext(),
                request.history(), caller);

        // 取预检和Agent工具调用的较大值（双重保障）
        int finalRisk = Math.max(preCheck.level(), response.riskLevel() == null ? 0 : response.riskLevel());
        String finalReason = response.riskLevel() != null && response.riskLevel() >= preCheck.level()
                ? response.riskReason()
                : preCheck.reason();

        // 如果预检发现了更高风险，用预检结果覆盖
        if (preCheck.level() > (response.riskLevel() == null ? 0 : response.riskLevel())) {
            response = new ChatResponse(response.answer(), response.sources(), finalRisk, finalReason);
        }

        memoryService.recordTurn(caller, "assistant", response.answer(), finalRisk);
        memoryService.recordMood(caller, request.question(), finalRisk);
        memoryService.maybeExtractFacts(caller);
        return response;
    }

    /**
     * 流式对话（SSE）：边生成边推送。
     * 同样在流开始前强制做一次风险预检。
     */
    @PostMapping(value = "/chat/stream", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
    public Flux<ServerSentEvent<Object>> chatStream(@RequestBody ChatRequest request,
                             @RequestHeader(value = "X-User-Id", required = false) String userId,
                             @RequestHeader(value = "X-User-Name", required = false) String userName,
                             @RequestHeader(value = "X-User-Role", required = false) String userRole) {
        Caller caller = Caller.from(userId, userName, userRole);
        ToolCallContext ctx = new ToolCallContext();
        StringBuilder full = new StringBuilder();
        memoryService.recordTurn(caller, "user", request.question(), null);

        // 🛡️ 强制风险预检
        String emotionCtx = request.emotionContext() instanceof String s ? s : null;
        RiskEvaluator.RiskResult preCheck = riskEvaluator.evaluate(request.question(), emotionCtx);
        // 将预检结果写入context，作为兜底（Agent工具调用可能覆盖为更高值）
        if (preCheck.level() > ctx.getRiskLevel()) {
            ctx.setRisk(preCheck.level(), preCheck.reason());
        }

        return ragService
                .streamAnswer(request.question(), request.emotionContext(), request.history(), ctx, caller)
                .map(token -> {
                    full.append(token);
                    return ServerSentEvent.<Object>builder(Map.of("t", token)).event("token").build();
                })
                .doOnComplete(() -> {
                    // 取预检和Agent工具调用的较大值
                    int finalRisk = Math.max(preCheck.level(), ctx.getRiskLevel());
                    memoryService.recordTurn(caller, "assistant", full.toString(), finalRisk);
                    memoryService.recordMood(caller, request.question(), finalRisk);
                    memoryService.maybeExtractFacts(caller);
                })
                .concatWith(Flux.defer(() -> {
                    int finalRisk = Math.max(preCheck.level(), ctx.getRiskLevel());
                    String finalReason = ctx.getRiskLevel() >= preCheck.level()
                            ? ctx.getRiskReason() : preCheck.reason();
                    Map<String, Object> meta = new LinkedHashMap<>();
                    meta.put("sources", ctx.getSources());
                    meta.put("riskLevel", finalRisk);
                    meta.put("riskReason", finalReason);
                    return Flux.just(
                            ServerSentEvent.<Object>builder(meta).event("meta").build(),
                            ServerSentEvent.<Object>builder(Map.of("ok", true)).event("done").build());
                }))
                .onErrorResume(e -> Flux.just(ServerSentEvent.<Object>builder(
                                Map.of("message", e.getMessage() == null ? "生成失败" : e.getMessage()))
                        .event("error").build()));
    }

    /** 仅检索，返回命中的知识片段（调试/评测用） */
    @GetMapping("/rag/retrieve")
    public List<SourceItem> retrieve(@RequestParam String question) {
        return ragService.retrieve(question);
    }
}
