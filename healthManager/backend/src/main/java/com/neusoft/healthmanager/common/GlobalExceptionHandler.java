package com.neusoft.healthmanager.common;

import lombok.extern.slf4j.Slf4j;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.validation.FieldError;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.MissingServletRequestParameterException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;

/** 全局异常兜底：业务异常同步 HTTP 状态码；参数错误返回 400；未知异常 500 */
@Slf4j
@RestControllerAdvice
public class GlobalExceptionHandler {

    @ExceptionHandler(BusinessException.class)
    public ResponseEntity<Result<Void>> handleBusiness(BusinessException e) {
        return respond(e.getCode(), e.getMessage());
    }

    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ResponseEntity<Result<Void>> handleValid(MethodArgumentNotValidException e) {
        FieldError fe = e.getBindingResult().getFieldError();
        String msg = fe == null ? "参数校验失败" : fe.getDefaultMessage();
        return respond(400, msg);
    }

    /** JSON 体解析失败、路径/查询参数类型不匹配、缺失必填参数：都属于客户端错误 */
    @ExceptionHandler({HttpMessageNotReadableException.class,
            MethodArgumentTypeMismatchException.class,
            MissingServletRequestParameterException.class})
    public ResponseEntity<Result<Void>> handleBadRequest(Exception e) {
        log.warn("请求参数错误：{}", e.getMessage());
        return respond(400, "请求参数格式不正确");
    }

    @ExceptionHandler(Exception.class)
    public ResponseEntity<Result<Void>> handleOther(Exception e) {
        log.error("系统异常", e);
        return respond(500, "系统繁忙，请稍后重试");
    }

    /** code 同步为 HTTP 状态码，网关/监控/调用方才能按状态码判断成败 */
    private ResponseEntity<Result<Void>> respond(int code, String message) {
        HttpStatus status;
        try {
            status = HttpStatus.valueOf(code);
        } catch (Exception ignore) {
            status = HttpStatus.OK;
        }
        return ResponseEntity.status(status).body(Result.error(code, message));
    }
}
