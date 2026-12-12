import { ExternalLink, Play, Clock, Eye, TrendingUp } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";

interface VideoRecommendation {
  title: string;
  url: string;
  channel: string;
  thumbnail?: string;
  duration?: string;
  description?: string;
  view_count?: number;
  video_id?: string;
  related_co?: string;
  relevance_score?: number;
}

interface VideoRecommendationCardProps {
  video: VideoRecommendation;
  onWatch?: () => void;
}

export default function VideoRecommendationCard({ video, onWatch }: VideoRecommendationCardProps) {
  const handleWatch = () => {
    window.open(video.url, "_blank", "noopener,noreferrer");
    onWatch?.();
  };

  const formatViewCount = (count?: number) => {
    if (!count) return "N/A";
    if (count >= 1000000) return `${(count / 1000000).toFixed(1)}M`;
    if (count >= 1000) return `${(count / 1000).toFixed(1)}K`;
    return count.toString();
  };

  const getRelevanceBadge = (score?: number) => {
    if (!score) return null;
    if (score >= 80) return { label: "Highly Relevant", variant: "default" as const };
    if (score >= 60) return { label: "Relevant", variant: "secondary" as const };
    return { label: "Related", variant: "outline" as const };
  };

  const relevanceBadge = getRelevanceBadge(video.relevance_score);

  return (
    <div className="glass-panel p-4 hover:border-primary/50 transition-all duration-200 group">
      <div className="flex gap-4">
        {/* Thumbnail */}
        <div className="relative flex-shrink-0 w-40 h-24 rounded-lg overflow-hidden bg-secondary">
          {video.thumbnail ? (
            <img
              src={video.thumbnail}
              alt={video.title}
              className="w-full h-full object-cover"
              onError={(e) => {
                // Fallback if thumbnail fails to load
                e.currentTarget.src = `https://img.youtube.com/vi/${video.video_id}/hqdefault.jpg`;
              }}
            />
          ) : (
            <div className="w-full h-full flex items-center justify-center">
              <Play className="w-8 h-8 text-muted-foreground" />
            </div>
          )}
          
          {/* Duration overlay */}
          {video.duration && (
            <div className="absolute bottom-1 right-1 bg-black/80 text-white text-xs px-1.5 py-0.5 rounded flex items-center gap-1">
              <Clock className="w-3 h-3" />
              {video.duration}
            </div>
          )}

          {/* Play button overlay on hover */}
          <div className="absolute inset-0 bg-black/40 opacity-0 group-hover:opacity-100 transition-opacity flex items-center justify-center">
            <div className="w-12 h-12 rounded-full bg-primary flex items-center justify-center">
              <Play className="w-6 h-6 text-primary-foreground fill-current" />
            </div>
          </div>
        </div>

        {/* Content */}
        <div className="flex-1 min-w-0">
          <div className="flex items-start justify-between gap-2 mb-2">
            <h3 className="font-medium text-sm line-clamp-2 group-hover:text-primary transition-colors">
              {video.title}
            </h3>
            {relevanceBadge && (
              <Badge variant={relevanceBadge.variant} className="text-xs shrink-0">
                <TrendingUp className="w-3 h-3 mr-1" />
                {relevanceBadge.label}
              </Badge>
            )}
          </div>

          <p className="text-xs text-muted-foreground mb-2">{video.channel}</p>

          {video.description && (
            <p className="text-xs text-muted-foreground line-clamp-2 mb-3">
              {video.description}
            </p>
          )}

          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3 text-xs text-muted-foreground">
              {video.view_count !== undefined && (
                <div className="flex items-center gap-1">
                  <Eye className="w-3 h-3" />
                  {formatViewCount(video.view_count)} views
                </div>
              )}
              {video.related_co && (
                <Badge variant="outline" className="text-xs">
                  {video.related_co}
                </Badge>
              )}
            </div>

            <Button
              size="sm"
              variant="outline"
              onClick={handleWatch}
              className="gap-2 text-xs h-7"
            >
              Watch
              <ExternalLink className="w-3 h-3" />
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
}
