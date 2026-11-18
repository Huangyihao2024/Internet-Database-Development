<?php
/** 赛事关注通知与状态摘要去重。负责人：王乐之（2411302）；AI辅助开发。 */
namespace common\services;
use common\models\{FootballMatch,MatchFavorite,TeamFavorite};
use Yii;
class MatchNotificationService {
    public const FIELDS=['kicks_off_at','stadium_id','status','normal_home','normal_away','extra_home','extra_away','penalty_home','penalty_away','home_team_id','away_team_id'];
    /** 统一字符串形式，避免MySQL整数与表单字符串产生无效变更。 */
    public static function snapshot(array $attributes): array {
        $state=[];foreach(self::FIELDS as $key)$state[$key]=isset($attributes[$key])?(string)$attributes[$key]:null;
        return $state;
    }
    /** 收藏比赛后发送当前赛况，同一用户同一赛况只发送一次。 */
    public static function notifyUser(FootballMatch $match,int $userId): bool {
        $state=self::snapshot($match->attributes);
        $key='match:'.$match->id.':user:'.$userId.':'.hash('sha256',json_encode($state));
        $name=$match->homeTeam->name.' vs '.$match->awayTeam->name;
        $content=$name."\n开赛时间：".$match->kicks_off_at." UTC\n状态：".(['finished'=>'已结束','scheduled'=>'未开赛','postponed'=>'已延期'][$match->status]??$match->status);
        if($match->status==='finished'){
            $content.="\n比分：".((int)$match->normal_home+(int)$match->extra_home).' : '.((int)$match->normal_away+(int)$match->extra_away);
            if($match->penalty_home!==null)$content.="\n点球大战：".$match->penalty_home.' : '.$match->penalty_away;
        }
        $content.="\n比赛详情：/index.php/match/view?id=".$match->id;
        return NotificationService::notifyUser($userId,'赛事关注更新：'.$name,$content,$key);
    }
    /** 后台保存和导入提交后，通知比赛收藏者及两队收藏者，按用户合并。 */
    public static function notifyFollowers(FootballMatch $match,array $before): int {
        if(self::snapshot($before)===self::snapshot($match->attributes))return 0;
        $users=MatchFavorite::find()->select('user_id')->where(['match_id'=>$match->id])->column();
        $users=array_unique(array_merge($users,TeamFavorite::find()->select('user_id')->where(['team_id'=>[$match->home_team_id,$match->away_team_id]])->column()));
        $sent=0;foreach($users as $userId)try{if(self::notifyUser($match,(int)$userId))$sent++;}catch(\Throwable $e){Yii::error(['event'=>'match_notification_failed','match_id'=>$match->id,'user_id'=>$userId],'team.mail');}
        return $sent;
    }
}
